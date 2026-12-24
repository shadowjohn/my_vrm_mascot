"""Check the actual rendered open-palm silhouettes and package the two 2mv input sets."""
import json, hashlib, math, subprocess, sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from PIL import Image
project=Path(__file__).resolve().parents[2]
out=project/'output'/'life-wuri'
checker=project/'skills/tall-vrm-from-art/scripts/check_tall.py'
def check(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',checker,*args]))
def sha(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
model=out/'xiaohe.vrm'
proof={'vrm':check('vrm',model,'--require-fingers'),'sets':{},'silhouettes':{}}
assert proof['vrm']['humanoid']==52 and proof['vrm']['fingers']==30
for sub in ('shape','shape-gray'):
 group=out/sub
 doc=check('views',group,'--side','left')
 assert not doc['warnings']
 proof['sets'][sub]=doc
 for view in ('front','back'):
  im=Image.open(group/(view+'.png'))
  assert im.size==(2304,2304) and im.mode=='RGBA'
  mask=np.asarray(im.getchannel('A'))>96
  lo,top,hi,base=doc['views'][view]['alpha8_bbox']
  px=(base-top)/1.645181
  # Scan a 64 mm arc about the palm, counting transparent intervals between fingers.
  t=np.linspace(-1.28,1.65,1200)
  for sign in [-1,1]:
   x=np.rint(im.width/2+sign*px*(.742+.064*np.cos(t))).astype(int)
   y=np.rint(base-px*(1.254+.064*np.sin(t))).astype(int)
   hits=mask[y,x]
   cuts=np.flatnonzero(np.diff(hits.astype(np.int8)))
   gaps=np.diff(t[cuts])[1::2]*.064*px
   assert not hits[0] and not hits[-1] and len(cuts)==10 and min(gaps)>7,(sub,view,sign,cuts)
   name='screen-left' if sign==-1 else 'screen-right'
   proof['silhouettes'][sub+'/'+view+'/'+name]={'fingers':len(cuts)//2,'gapArcPixels':gaps.round(1).tolist()}
 assert doc['views']['front']['alpha8_bbox']==doc['views']['back']['alpha8_bbox']
 target=out/('xiaohe-2mv-'+('color' if sub=='shape' else 'gray')+'.zip')
 with ZipFile(target,'w',compression=ZIP_DEFLATED) as z:
  for key in ('front','side','back'):z.write(group/(key+'.png'),key+'.png')
 with ZipFile(target) as z:
  assert z.testzip() is None
  for nm in z.namelist(): assert z.read(nm)==(group/nm).read_bytes()
 proof['sets'][sub]['zipSHA256']=sha(target)
proof['files']={name:sha(out/name) for name in ('index.html','face.png','hand.png')}
(out/'checks.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
print('PASS',json.dumps(proof['silhouettes']))
