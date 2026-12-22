"""Create a chaptered 720p preview from the three checked 1080p episodes."""
from pathlib import Path
import subprocess
import hashlib
import json

from finish import ROOT, FILMS, run

EPISODES = (("hotpot", "EP05 最後一顆貢丸"),
            ("retouch", "EP08 阿寶的 AI 修圖"),
            ("sign", "EP03 爸爸，簽個名"))


def main():
    args, streams, inputs, cuts = [], [], [], []
    at = 0
    meta = ";FFMETADATA1\ntitle=大閔家的日常 · 三集連播\nartist=3WA\n"
    for i, (film, title) in enumerate(EPISODES):
        name, seconds, _ = FILMS[film]
        source = ROOT / (name + ".mp4")
        data = json.loads((ROOT / (film+"-check.json")).read_text(encoding="utf-8"))
        if hashlib.sha256(source.read_bytes()).hexdigest() != data["sha256"]:
            raise RuntimeError("Check the master before assembling: " + film)
        args += ["-i", source]
        streams.append(f"[{i}:v]scale=1280:720:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[v{i}];"
                       f"[{i}:a]atrim=duration={seconds},asetpts=PTS-STARTPTS[a{i}]")
        inputs.append(f"[v{i}][a{i}]")
        cuts.append(at)
        meta += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={at*1000}\nEND={(at+seconds)*1000}\ntitle={title}\n"
        at += seconds
    chapters = ROOT / "series.ffmeta"
    chapters.write_text(meta, encoding="utf-8")
    streams.append("".join(inputs) + "concat=n=3:v=1:a=1[v][a]")
    out = ROOT / "3WA-Family-05-08-03-720p.mp4"
    run("-xerror", *args, "-f", "ffmetadata", "-i", chapters, "-filter_complex", ";".join(streams),
        "-map", "[v]", "-map", "[a]", "-map_metadata", "3", "-map_chapters", "3",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-tune", "animation",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-r", "24", "-g", "48", "-force_key_frames", ",".join(map(str, cuts)),
        "-c:a", "aac", "-ar", "48000", "-b:a", "224k", "-movflags", "+faststart", out)
    data = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-of", "json",
        "-show_entries", "chapter=start_time,end_time:chapter_tags=title:stream=codec_name,nb_frames,r_frame_rate,duration,width,height,sample_rate,channels", out]))
    v, a = data["streams"][:2]
    assert (v["width"],v["height"],v["r_frame_rate"],int(v["nb_frames"])) == (1280,720,"24/1",at*24)
    assert (a["codec_name"],a["sample_rate"],a["channels"]) == ("aac","48000",2)
    assert all(abs(float(s["duration"])-at)<.03 for s in [v,a])
    assert [float(ch["start_time"]) for ch in data["chapters"]] == cuts
    run("-xerror", "-i", out, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    data.update(name=out.name, bytes=out.stat().st_size, sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    (ROOT / "reel-check.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(data)


if __name__ == "__main__":
    main()
