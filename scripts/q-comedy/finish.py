"""Assemble the offline renders, decode both tracks and make a review sheet."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2] / "output" / "q-comedy"
FILMS = {
    "hotpot": ("EP05-Last-Meatball-Q", 40, [1.38,3.28,5.25,7.22,9.24,11.42,13.35,15.25,18.61,21.75,24.47,27.56,30,32.48,35.06,38.62]),
    "retouch": ("EP08-Family-Retouch-Q", 30, [1.2,3.63,4.87,6.42,8.89,11.96,13.27,15.24,17.31,18.88,20.91,22.5,23.83,25.69,27.96,29.65]),
    "sign": ("EP03-Autograph-Q", 30, [1.3,3.48,5.72,7.1,9.55,11.08,12.94,15.5,17.42,19.34,21.02,22.56,24.75,26.68,27.93,29.6]),
    "bed": ("Who-Is-Still-Awake-Q", 25, [1.5,3.25,4.9,6.08,7.5,9,10.81,12.17,14.19,15.92,17.13,19,21.3,22.38,23,24.58]),
    "rage": ("MsWei-Power-Q", 30, [1.2,3.19,4.8,6.25,7.4,9.54,11.3,12.22,14.3,17.24,19.12,21.6,23.7,24.95,27.2,29.75])
}


def run(*args):
    return subprocess.run(["ffmpeg","-v","error","-nostdin","-y",*args],check=True)


def finish(film):
    name, length, shots = FILMS[film]
    src = ROOT / film / "frames"
    for i in range(length * 24):
        if not (src / f"{i:04d}.jpg").is_file():
            raise RuntimeError(f"Missing {film} frame {i}")
    dest = ROOT / (name+".mp4")
    mix = ["-map","0:v","-map","1:a"]
    if film in ("bed","sign","retouch"):
        lines = ROOT / ("dialogue.wav" if film == "bed" else film+"-lines.wav")
        mix = ["-i", lines, "-filter_complex",
               "[1:a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.94:level=0:latency=1[a]",
               "-map","0:v","-map","[a]"]
    run("-framerate","24","-i",src/"%04d.jpg","-i",ROOT/(film+".wav"),*mix,
        "-vf","scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",
        "-c:v","libx264","-crf","15","-tune","animation","-preset","fast","-g","48",
        "-c:a","aac","-b:a","224k","-ar","48000","-t",str(length),"-movflags","+faststart",dest)
    data = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
            "stream=codec_name,width,height,r_frame_rate,sample_rate,channels,nb_frames,duration",
            "-of","json",dest]))
    v,a = data["streams"]
    assert (v["codec_name"],v["width"],v["height"],v["r_frame_rate"],int(v["nb_frames"])) == ("h264",1920,1080,"24/1",length*24)
    assert (a["codec_name"],a["sample_rate"],a["channels"]) == ("aac","48000",2)
    assert all(abs(float(s["duration"])-length)<.03 for s in [v,a])
    run("-xerror","-i",dest,"-f","null","-")
    selection = "+".join(f"eq(n,{round(t*24)})" for t in shots)
    run("-i",dest,"-vf",f"select='{selection}',scale=416:234,tile=4x4",
        "-frames:v","1","-q:v","2",ROOT/(film+"-story.jpg"))
    data.update(name=dest.name, bytes=dest.stat().st_size, sha256=hashlib.sha256(dest.read_bytes()).hexdigest(), shots=shots)
    (ROOT/(film+"-check.json")).write_text(json.dumps(data,indent=2),encoding="utf-8")
    print(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("film",choices=FILMS)
    finish(parser.parse_args().film)
