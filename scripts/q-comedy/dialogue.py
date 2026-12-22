"""Process two local zh-TW lines and cache jaw motion for 48 Hz posing."""
import numpy as np
from pathlib import Path
import json
from scipy.io import wavfile
from scipy import signal

OUT=Path(__file__).resolve().parents[2]/'output/q-comedy'
fs=48000
stereo=np.zeros((25*fs,2))
jaw={}
for name,pitch,time,level,pan in [('lights',1.03,1.06,.48,-.12),('one',1.29,17.77,.52,.21)]:
    hz,w=wavfile.read(OUT/(name+'.wav'))
    w=w.astype('float64')
    w/=abs(w).max()
    active=np.where(abs(w)>.013)[0]
    w=w[max(0,active[0]-320):active[-1]+660]
    w=signal.resample_poly(w,fs,round(hz*pitch))
    w=signal.sosfilt(signal.butter(2,110,btype='highpass',fs=fs,output='sos'),w)
    w=np.tanh(w*2.05)*level
    w[:160]*=np.linspace(0,1,160)
    w[-330:]*=np.linspace(1,0,330)
    print(name,'start',time,'end',round(time+len(w)/fs,3))
    sig=np.zeros(25*fs)
    i=round(time*fs)
    sig[i:i+len(w)]=w
    a=np.sqrt((sig.reshape(-1,1000)**2).mean(axis=1))
    jaw[name]=np.minimum(.94,np.convolve(a,[.13,.27,.34,.20,.06],'same')*7.6).round(4).tolist()
    stereo+=np.stack([sig*(1-pan),sig*(1+pan)],axis=1)
    stereo[1800:]+=np.column_stack([sig[:-1800],sig[:-1800]])*.061
(OUT/'jaw.json').write_text(json.dumps(jaw))
wavfile.write(OUT/'dialogue.wav',fs,(stereo*32767).astype('<i2'))
