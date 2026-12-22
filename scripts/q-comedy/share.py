"""Create 720p sharing copies and audit them against the approved local masters."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from finish import ROOT, FILMS, run


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(path, width, length):
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_name,width,height,r_frame_rate,sample_rate,channels,nb_frames,duration,pix_fmt",
        "-of", "json", path]))
    video, audio = info["streams"]
    assert (video["codec_name"], video["width"], video["height"], video["pix_fmt"]) == (
        "h264", width, width * 9 // 16, "yuv420p")
    assert video["r_frame_rate"] == "24/1" and int(video["nb_frames"]) == length * 24
    assert (audio["codec_name"], audio["sample_rate"], audio["channels"]) == ("aac", "48000", 2)
    assert all(abs(float(s["duration"]) - length) < .03 for s in [video, audio])
    run("-xerror", "-i", path, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    audio_hash = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-c:a", "copy",
        "-f", "hash", "-hash", "sha256", "-"]).decode().strip().split("=")[1]
    return dict(file=path.name, bytes=path.stat().st_size, sha256=digest(path),
                aac_sha256=audio_hash, streams=[video, audio])


def share(film, title, cover):
    name, length, shots = FILMS[film]
    master = ROOT / (name + ".mp4")
    mobile = ROOT / (name + "-720p.mp4")
    original = verify(master, 1920, length)
    check = json.loads((ROOT / (film + "-check.json")).read_text(encoding="utf-8"))
    if original["sha256"] != check["sha256"]:
        raise ValueError("Master changed since finish.py ran")
    run("-xerror", "-i", master, "-map", "0:v:0", "-map", "0:a:0",
        "-vf", "scale=1280:720:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "19",
        "-g", "48", "-c:a", "copy", "-movflags", "+faststart",
        "-metadata", "title="+title, "-metadata", "artist=3WA", mobile)
    copy = verify(mobile, 1280, length)
    if original["aac_sha256"] != copy["aac_sha256"]:
        raise ValueError("The AAC packets changed")
    run("-ss", str(cover), "-i", master, "-frames:v", "1", "-q:v", "2", ROOT / (name+"-Cover.jpg"))
    selection = "+".join(f"eq(n,{round(t*24)})" for t in shots)
    run("-i", mobile, "-vf", f"select='{selection}',scale=352:198,tile=4x4",
        "-frames:v", "1", "-q:v", "2", ROOT / (name+"-Review.jpg"))
    print(mobile.name, copy["bytes"], copy["sha256"])
    return dict(title=title, cover_second=cover, review_seconds=shots, versions=[original, copy])


if __name__ == "__main__":
    models = ["damin", "mswei", "second", "second-one", "hayama", "xiaohei", "zhengwei"]
    report = dict(models={p+".vrm": digest(ROOT.parents[1]/"models"/(p+".vrm")) for p in models},
                  films=[share("bed", "誰還沒睡？", 10.84), share("rage", "魏小姐的殺氣", 9.5)])
    (ROOT/"verified.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
