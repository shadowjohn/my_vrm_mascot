"""Make a chaptered, size-budgeted 720p share copy without touching the approved reel."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from finish import ROOT, run


def audio_hash(path):
    return sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", path,
                            "-map", "0:a:0", "-c:a", "copy", "-f", "hash", "-hash",
                            "sha256", "-"]).decode().strip().split("=")[1]


def main():
    source = json.loads((ROOT / "reel-check.json").read_text(encoding="utf-8"))
    reel = ROOT / source["name"]
    if sha256(reel.read_bytes()).hexdigest() != source["sha256"]:
        raise RuntimeError("The local reel has changed since it was checked")
    out = ROOT / (reel.stem + "-share.mp4")
    with TemporaryDirectory(dir=ROOT, prefix="share-") as work:
        # Allow for the original AAC, chapters and MP4 index within 20 MB.
        options = ["-xerror", "-i", reel, "-map", "0:v:0", "-c:v", "libx264",
                   "-b:v", "1310k", "-preset", "slow", "-tune", "animation",
                   "-pix_fmt", "yuv420p", "-g", "48", "-force_key_frames", "0,40,70",
                   "-passlogfile", str(Path(work) / "pass")]
        run(*options, "-pass", "1", "-an", "-f", "null", os.devnull)
        run(*options, "-pass", "2", "-map", "0:a:0", "-c:a", "copy", "-map_metadata",
            "0", "-map_chapters", "0", "-movflags", "+faststart", out)
    if out.stat().st_size >= 20_000_000:
        raise RuntimeError("Share copy exceeds the target size")
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_entries",
        "chapter=start_time,end_time:chapter_tags=title:stream=codec_name,nb_frames,r_frame_rate,duration,width,height,sample_rate,channels", out]))
    if info["chapters"] != source["chapters"]:
        raise RuntimeError("Chapter timing or titles changed")
    for index in [0, 1]:
        for k, value in source["streams"][index].items():
            if k != "side_data_list" and info["streams"][index].get(k) != value:
                raise RuntimeError("Stream properties changed: "+k)
    audio = audio_hash(reel)
    if audio != audio_hash(out):
        raise RuntimeError("Audio packets changed")
    run("-xerror", "-i", out, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    info.update(name=out.name, bytes=out.stat().st_size, sha256=sha256(out.read_bytes()).hexdigest(),
                source_sha256=source["sha256"], aac_sha256=audio)
    (ROOT / "series-share-check.json").write_text(json.dumps(info, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(out.name, info["bytes"], info["sha256"])


if __name__ == "__main__":
    main()
