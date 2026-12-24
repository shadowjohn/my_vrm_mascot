"""Original LIFE characters. Build the 20 x 4 wardrobe from the mascot project."""
from pathlib import Path
import argparse
import base64
import gzip
import json
import hashlib
import numpy as np
from forms import parts
from hands import add_hands, round_palms
from pack import write
from cast_heads import portrait

OUT = Path(__file__).resolve().parents[2] / 'output' / 'life-wuri' / 'cast'
QA = OUT.parents[1] / 'life-wuri-qa'
LOOKS = ['針織開襟', '條紋短袖', '連帽運動', '襯衫背心']
# Name, stature in cm, build, skin, hair, wardrobe colour, glasses, initial look.
CAST = [
    ('小晴',152,'slim',   'F8C19A','392732','CF5A53',0,2),
    ('以安',161,'round',  'EBA57B','282435','28658F',1,1),
    ('若竹',166,'regular','FFD0A6','482F32','26796B',0,0),
    ('予彤',168,'slim',   'EFB389','662F26','914358',1,3),
    ('米粒',156,'round',  'F7BA8B','3B2B29','C06531',0,2),
    ('佳蓉',163,'regular','E29F75','4C2936','60487C',0,1),
    ('怡君',160,'slim',   'F2BC94','33272A','296879',1,3),
    ('麗卿',158,'round',  'DFA077','5D443D','AD4C4B',0,0),
    ('秋月',155,'regular','E4A57F','7D6F6C','775284',1,0),
    ('桂蘭',149,'slim',   'ECB68B','BBB9B3','397A84',0,3),
    ('阿澤',159,'round',  'D99268','25212A','397E68',0,1),
    ('宥辰',179,'slim',   'F5BE94','442C27','B54B33',1,2),
    ('柏宇',174,'regular','E4A578','27222A','2F6084',0,3),
    ('阿岳',183,'regular','BC7650','221D25','456858',0,1),
    ('家豪',171,'round',  'E7A87C','3D2A26','B2702C',0,0),
    ('志遠',181,'slim',   'DA966C','2F242B','374965',1,3),
    ('明哲',175,'round',  'C2845C','42383B','376C75',0,2),
    ('文彬',169,'regular','DCA37D','585152','875449',1,0),
    ('添福',165,'slim',   'D18F61','938985','4C6482',0,1),
    ('阿松',163,'round',  'E3A178','D5CEC2','686B40',1,2),
]
PEOPLE = [
    dict(id=i+1, name=n, age=(14,18,23,28,34,41,49,57,68,77)[i%10], style=i%10+1,
         sex='F' if i<10 else 'M', height=h, shape=b, skin='#'+s, hair='#'+hair,
         color='#'+c, glasses=bool(g), look=look)
    for i,(n,h,b,s,hair,c,g,look) in enumerate(CAST)
]


def registry():
    OUT.mkdir(exist_ok=True, parents=True)
    for folder in ('vrm','assets','portraits','shape'):
        (OUT / folder).mkdir(exist_ok=True)
    (OUT/'people.js').write_text('window.PEOPLE='+json.dumps(PEOPLE,ensure_ascii=False)+';\n', encoding='utf-8')


def proportion(person, head):
    """Fit both rest mesh and bind pose using a continuous torso and sleeve profile."""
    male = person['sex']=='M'
    young = person['age']<16
    slim = person['shape']=='slim'
    size = {'slim':-.43, 'regular':.0, 'round':1.}[person['shape']]
    # Vary pelvis, middle, shoulder breadth, arm thickness and posture separately.
    hip = 1 + .245*size - .035*male
    waist = 1 + .425*size + .045*male
    shoulder = 1 + .125*size + .107*male - .035*young
    arm = 1 + .177*size + .025*male
    belly = (.031 if not male else .044)*max(0, size)
    stature = person['height']*.01
    scale = stature/1.645
    reach = .98 if young else 1.026 if male else .993
    hs = scale*(1+.08*young-.035*male+.025*size)
    crown = max(p['verts'][:,1].max() for p in head)
    # The registry records total dressed height, including the hair.
    neck = stature-(crown-1.33)*hs
    chest = neck-.076*scale
    pelvis = (.491 if young else .525 if slim else .506)*stature
    depth = 1+.06*male
    hw = hs*(1+.044*size+.023*male)
    def transform(a, face=False):
        x,y,z = a.T
        if face:
            return np.column_stack((x*hw, neck+(y-1.33)*hs, z*hs))
        ax = abs(x)
        t = np.clip((ax-.164)/.101,0,1)*np.clip((y-1.092)/.065,0,1)
        base = [0,.16,.45,.7,.835,.963,1.06,1.162,1.235,1.30,1.338,1.405]
        sx = np.interp(y, base, [1,1+.04*size,1+.15*size,hip,hip,
                        waist,waist,shoulder+.083*size,shoulder,shoulder,1+.08*male,1])
        sz = np.interp(y, base, [1,1+.04*size,1+.17*size,1+.234*size,hip,
                        waist,waist,depth+.23*size,depth+.09*size,depth,1+.04*male,1])
        sy = np.interp(y,[0,.08,.446,.848,1.254,1.33,1.415],
                       [0,.08*scale,pelvis*.526,pelvis,chest,neck,neck+.085*hs])
        # Preserve wrist dimensions and finger spread even on the broadest sleeves.
        s = 1+(arm-1)*np.clip((.675-ax)/.275,0,1)
        rx = .175*shoulder+(ax-.175)*reach
        x2 = (1-t)*x*sx + t*np.sign(x)*rx
        y2 = (1-t)*sy + t*(chest+(y-1.254)*scale*s)
        z2 = (1-t)*(z*sz + belly*np.exp(-((y-.996)/.139)**2)) + t*z*s
        return np.column_stack((scale*x2,y2,scale*z2))
    return transform


def hands(bones):
    finger_bones = {k:bones[k] for k in ('leftHand','rightHand')}
    hand = []
    add_hands(finger_bones,hand)
    round_palms(hand,QA/'palm')
    return finger_bones,hand


def fit(group, transform, face=False):
    original = np.vstack([p['verts'] for p in group])
    result = transform(original,face)
    i = 0
    for p in group:
        q = dict(p)
        v = q['verts'] = result[i:i+len(p['verts'])]
        i += len(v)
        if 'morphs' in p:
            q['morphs'] = {k:transform(p['verts']+d,face)-v for k,d in p['morphs'].items()}
        yield q


def build(person, looks):
    from cast_clothes import dress
    parts.clear()
    portrait(person['skin'],person)
    head = parts.copy()
    transform = proportion(person,head)
    face = list(fit(head,transform,True))
    reports = []
    for index,look in enumerate(looks):
        parts.clear()
        bones = dress(person['skin'],person,look)
        if not index:
            finger_bones,hand = hands(bones)
            for p in hand:
                c = person['skin']
                if p['name'].endswith('Nail'):
                    c = '#'+''.join('%02x'%round(.67*x+.33*y) for x,y in zip(bytes.fromhex(c[1:]),(255,228,215)))
                p['color'] = c
            palms = list(fit(hand,transform))
        assert all(np.allclose(bones[k][1],finger_bones[k][1]) for k in ('leftHand','rightHand'))
        bones.update(finger_bones)
        assert len(bones)==52
        rig = {k:(par,transform(np.array([loc]),k=='head')[0].tolist()) for k,(par,loc) in bones.items()}
        mesh = list(fit(parts,transform))+palms+face
        v = np.vstack([p['verts'] for p in mesh])
        assert abs(v[:,1].min())<.0001 and abs(v[:,1].max()-person['height']*.01)<.0001
        name = f"{person['id']:02d}-{look}"
        dest = OUT/'vrm'/(name+'.vrm')
        write(dest,rig,mesh,title=f"{person['name']} / {LOOKS[look]}")
        payload = dest.read_bytes()
        packed = base64.b64encode(gzip.compress(payload,compresslevel=2,mtime=0)).decode()
        (OUT/'assets'/(name+'.js')).write_text(f'window.castData("{name}","{packed}");\n',encoding='ascii')
        reports.append(dict(key=name, bones=len(rig), triangles=sum(len(p['faces']) for p in mesh),
                            bounds=[v.min(0).tolist(),v.max(0).tolist()],sha256=hashlib.sha256(payload).hexdigest()))
    return reports


def batch(i):
    person = PEOPLE[i-1]
    all_looks = [person['look']]+[j for j in range(4) if j!=person['look']]
    report = build(person,all_looks)
    print(person['name'], [r['triangles'] for r in report],flush=True)
    return report


if __name__=='__main__':
    import concurrent.futures
    parser = argparse.ArgumentParser()
    parser.add_argument('--registry',action='store_true')
    parser.add_argument('--people',nargs='+',type=int,default=list(range(1,21)),choices=range(1,21))
    parser.add_argument('--jobs',type=int,default=3)
    args = parser.parse_args()
    registry()
    if not args.registry:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as pool:
            reports = [r for group in pool.map(batch,args.people) for r in group]
        if len(set(args.people))==20:
            (OUT/'manifest.json').write_text(json.dumps(reports,indent=1),encoding='utf-8')
