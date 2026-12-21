"""Generate the 60-second score, event-locked effects, stereo stems and delivery WAV."""
import argparse
from pathlib import Path
import hashlib
import json
from scipy.io import wavfile
from instruments import RATE, LENGTH, np, bp, smooth, maximum_filter1d, signal
from rooftop import score
from foley import sounds, rooftop_wind

HOME=Path(__file__).resolve().parent
SOUNDS=set("bell block clash dash finish heavy hit jump kick land punch shutter step whoosh".split())


def inputs(path):
    events=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(events,list) or not events:
        raise ValueError("Expected a nonempty event timeline")
    for i,e in enumerate(events):
        if not (e['type'] in SOUNDS and 0<=e['t']<60 and round(e['t']*RATE)<LENGTH
                and -1<=e.get('pan',0.)<=1 and 0<=e.get('gain',1.)<=2):
            raise ValueError(f'Invalid cue {i}: {e}')
    return events


def gain_curve(events):
    g=np.ones(LENGTH,'f')
    for e in events:
        t=e['t']
        level={'heavy':.59,'clash':.52,'kick':.36,'punch':.33,'block':.29,'bell':.26,
               'shutter':.29,'finish':.36,'land':.14,'dash':.12}.get(e['type'],.068)
        a=round((t-.031)*RATE)
        i=max(0,a)
        j=min(LENGTH,round((t+.16+level*.38)*RATE))
        ts=(np.arange(i,j)-a)/RATE
        dip=1.-level*smooth(ts/.031)*smooth((j-i-ts*RATE)/(j-i-.073*RATE))
        g[i:j]=np.minimum(g[i:j],dip)
    return g[:,None]


def control(mix):
    # Shared stereo limiter with 4 ms of look-ahead and soft release.
    peak=np.max(np.abs(mix),axis=1)
    pk=maximum_filter1d(peak,1461)
    coeff=np.minimum(1.,.875/np.maximum(.00001,pk))
    attack=signal.oaconvolve(1.-coeff,np.ones(384,'f')/384,mode='same')
    dec=np.exp(-np.arange(8400)/1860).astype('f')
    rel=signal.oaconvolve(attack,dec/dec.sum(),mode='full')[:LENGTH]
    return (1.-np.maximum(attack,.955*rel))[:,None]


def mixdown(src,dest):
    events=inputs(src)
    parts=score()
    score_keys=list(parts.keys())
    parts['foley']=sounds(events)
    parts['wind']=rooftop_wind()
    print('Rendered',len(events),'cues',flush=True)
    duck=gain_curve(events)
    levels=dict(drums=1.04,bass=.99,harmony=1.03,lead=.97,swells=.96,foley=.845,wind=1.)
    for name,y in parts.items():
        y*=levels[name]
        y[:]=bp(y,28,17900).astype('f')
        if name in score_keys:
            y*=duck
    bus=sum(parts.values())
    gain=1.34
    # Leave room for true-peak overshoot when transcoding to AAC.
    envelope=gain*control(bus*gain)*10**(-1.7/20)
    envelope[-21600:,0]*=smooth(np.linspace(1,0,21600))
    for y in parts.values():y*=envelope
    music=sum(parts[k] for k in score_keys)
    mix=music+parts['foley']+parts['wind']
    assert np.max(np.abs(mix))<.89
    dest.mkdir(exist_ok=True,parents=True)
    report={'sample_rate':RATE,'samples':LENGTH,'seconds':LENGTH/RATE,
            'events_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'cues':[dict(e,frame=round(RATE*e['t'])) for e in events],'stems':{}}
    for name,y in {**parts,'music':music,'mix':mix}.items():
        assert y.shape==(LENGTH,2) and np.isfinite(y).all()
        peak=float(np.max(np.abs(y)))
        rms=float(np.mean(y*y)**.5)
        trim=min(1.,.981/max(peak,.0001))
        path=dest/(name+'.wav')
        pcm=np.rint(y*(trim*32767)).astype('<i2')
        wavfile.write(path,RATE,pcm)
        fs,decoded=wavfile.read(path)
        assert fs==RATE and np.array_equal(decoded,pcm)
        report['stems'][name]={'restore_multiplier':1./trim,'peak':peak,'rms':rms,
                               'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        print(name,round(peak,4),round(rms,4),round(trim,4))
    (dest/'mix.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--events',type=Path,default=HOME.parent/'events.json')
    parser.add_argument('--dest',type=Path,default=HOME.parents[3]/'output/rebuild-wei-rematch/audio')
    args=parser.parse_args()
    mixdown(args.events.resolve(),args.dest.resolve())
