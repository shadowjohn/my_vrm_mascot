"""Encode the original 32 s take and check that the MP4 matches its shot clock."""
import json
from hashlib import sha256
from pathlib import Path
import subprocess as sp

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'output/well-night'
MOVIE = OUT/'Midnight-Swivel-Q.mp4'
FPS = 24
FRAMES = 32*FPS

def run(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y', *args],check=True)

def main():
    for k in range(FRAMES):
        if not (OUT/f'frames/{k:04}.jpg').is_file():
            raise FileNotFoundError(k)
    run('-framerate',str(FPS),'-i',OUT/'frames/%04d.jpg','-i',OUT/'score.wav',
        '-map','0:v:0','-map','1:a:0','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-c:v','libx264','-preset','fast','-crf','15','-tune','animation','-g','48',
        '-c:a','aac','-b:a','224k','-ar','48000','-t','32','-movflags','+faststart',
        '-metadata','title=午夜轉椅','-metadata','artist=3WA',MOVIE)
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',MOVIE]))
    video,audio=probe['streams']
    assert int(video['nb_frames'])==FRAMES and video['r_frame_rate']=='24/1'
    assert (video['width'],video['height'])==(1920,1080)
    assert audio['channels']==2 and audio['sample_rate']=='48000'
    assert all(abs(float(s['duration'])-32)<.002 for s in [video,audio])
    run('-i',MOVIE,'-map','0:v','-map','0:a','-f','null','-')
    sums={str(f.relative_to(ROOT)):sha256(f.read_bytes()).hexdigest()
          for f in [MOVIE,OUT/'score.wav',*(ROOT/f'models/{p}.vrm' for p in ['damin','mswei','abao'])]}
    (OUT/'check.json').write_text(json.dumps({'sha256':sums,**probe},indent=2),encoding='utf-8')
    for name,shots in [
        ('story',[20,66,158,185,201,228,286,324,382,468,510,540+18,601,650,674,767]),
        ('cuts',[f for s in [2.04,4,8,9.12,10.5,12.7,14.68,15.55,16.87,18.04,20.04,22.5,24.52,26.38,27.55,28.75,29.73]
                 for f in [int(-(-s*24//1))-1,int(-(-s*24//1))]])]:
        select='+'.join(f'eq(n,{i})' for i in shots)
        run('-i',MOVIE,'-vf',f"select='{select}',scale=416:234,tile=4x{(len(shots)+3)//4}",
            '-frames:v','1','-q:v','2',OUT/(name+'.jpg'))
    run('-ss','31.955','-i',MOVIE,'-frames:v','1','-q:v','1',OUT/'cover.jpg')
    print('Verified',MOVIE, MOVIE.stat().st_size, FRAMES,'frames, AAC stereo',sums[str(MOVIE.relative_to(ROOT))])

if __name__=='__main__':
    main()
