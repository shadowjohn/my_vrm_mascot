"""Pack 386 grayscale frames with the AAC track of the archived square film."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'output/gray-family-q-rebuild'
REF = ROOT / 'docs/comic-cast/GrayFiveQ/3WA-Gray-Five-Q.mp4'
NAME = "3WA-Gray-Family-Q"
FRAMES = 386
FPS = 30
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror"]


def require(value, label):
    if not value:
        raise ValueError(label)


def run(*args):
    return subprocess.check_output(args)


def probe(file):
    data = json.loads(run("ffprobe", "-v", "error", "-show_entries",
        "stream=codec_name,codec_type,width,height,avg_frame_rate,pix_fmt,color_space,"
        "sample_rate,channels,start_time,duration,duration_ts,time_base,nb_frames:format=duration,size",
        "-of", "json", file))
    return {s["codec_type"]:s for s in data["streams"]} | {"container": data["format"]}


def audio(file):
    # Check packet contents and AAC priming, including the negative timestamps in the reference.
    packets = json.loads(run("ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "packet=pts,dts,duration,size:packet_side_data=skip_samples,discard_padding",
        "-of", "json", file))["packets"]
    def digest(*codec):
        return run(*FF, "-i", file, "-map", "0:a:0", *codec,
                   "-f", "hash", "-hash", "sha256", "-").decode().strip().split("=")[1]
    return {"aac_sha256": digest("-c:a", "copy"), "pcm_sha256": digest("-c:a", "pcm_s16le"),
            "packets": len(packets), "first": packets[0],
            "timing_sha256": hashlib.sha256(json.dumps(packets, sort_keys=True).encode()).hexdigest()}


def window(file, size):
    # Threshold the average luma over multiple shots, ignoring compression ringing in the bars.
    data = run(*FF, "-i", file, "-vf", "select='not(mod(n,36))',extractplanes=y",
               "-fps_mode", "passthrough", "-f", "rawvideo", "-")
    avg = np.frombuffer(data, np.uint8).reshape(-1,size,size).mean(axis=(0,2))
    rows = np.flatnonzero(avg > 24)
    return [int(rows[0]), int(rows[-1])+1]


def encode(frames, dest, height, top):
    vf = ("scale=1440:776:flags=lanczos:in_range=pc:out_range=tv:in_color_matrix=bt601:"
          "out_color_matrix=bt709,format=yuv420p,hue=s=0,setsar=1")
    if height > 776:
        vf += f",pad=1440:{height}:0:{top}:black"
    # The last audio packet extends past the final frame; do not trim or force shortest.
    subprocess.run([*FF, "-framerate", str(FPS), "-start_number", "0", "-i", frames/"%04d.jpg",
                    "-i", REF, "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
                    "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-color_range", "tv", "-c:a", "copy", "-movflags", "+faststart", dest], check=True)


def verify(path, height, source):
    result = probe(path)
    vid = result["video"]
    require((vid["width"],vid["height"],vid["codec_name"],vid["pix_fmt"]) ==
            (1440,height,"h264","yuv420p"), vid)
    require(vid["avg_frame_rate"] == "30/1" and int(vid["nb_frames"]) == FRAMES and
            float(vid["start_time"]) == 0 and abs(float(vid["duration"])-FRAMES/FPS)<.00001, vid)
    result["checksums"] = audio(path)
    require(result["audio"] == source["audio"] and result["checksums"] == source["checksums"],
            "AAC packet payload, timestamps or decoded samples differ")
    stats = run(*FF, "-i", path, "-map","0:v:0","-map","0:a:0","-vf",
                "signalstats,metadata=mode=print:file=-", "-f","null","-")
    chroma = re.findall(rb"lavfi\.signalstats\.[UV](?:MIN|MAX)=(\d+)", stats)
    require(len(chroma) == FRAMES*4 and set(chroma) == {b"128"}, "Non-neutral chroma / missing frame")
    result["decoded"] = len(chroma)//4
    result["chroma_min_max"] = [128,128]
    if height == 1440:
        result["active_y"] = window(path,1440)
        require(result["active_y"] == [332,1108], result["active_y"])
    result["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


CHROME = """
const {chromium}=require('./skills/vrm-animation-director/scripts/node_modules/playwright')
const {pathToFileURL}=require('node:url')
const {basename}=require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',args:['--mute-audio']})
 const out={version:browser.version()}
 try{
   for(const file of process.argv.slice(1)){
     const page=await browser.newPage({offline:true})
     await page.goto(pathToFileURL(file).href,{waitUntil:'domcontentloaded'})
     await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2)
     const info=await page.locator('video').evaluate(async v=>{
       v.muted=true;v.pause()
       const results=[]
       for(const [from,to] of [[0,0.65],[3.5,4.16],[5.54,6.35],[9.15,9.87],[11.88,13]]){
         v.currentTime=from
         // Log seek and playback drops separately; seeking may discard queued surfaces.
         const start=performance.now()
         while((v.seeking||v.readyState<3)&&!v.error&&performance.now()-start<5000)
           await new Promise(resolve=>setTimeout(resolve,10))
         if(v.seeking||v.readyState<3||v.error)throw Error('Seek not ready at '+from)
         const before=v.getVideoPlaybackQuality()
         const n0=before.totalVideoFrames
         const t0=performance.now()
         await v.play()
         while(!v.ended&&!v.error&&v.currentTime<to&&performance.now()-t0<5000)
           await new Promise(resolve=>setTimeout(resolve,30))
         const q=v.getVideoPlaybackQuality()
         results.push({from,to:v.currentTime,ended:v.ended,error:v.error?.message,frames:q.totalVideoFrames-n0,dropped:q.droppedVideoFrames-before.droppedVideoFrames,droppedTotal:q.droppedVideoFrames})
         v.pause()
       }
       return {width:v.videoWidth,height:v.videoHeight,duration:v.duration,results}
     })
     assert(info.width===1440&&info.height===(file.endsWith('Wide.mp4')?776:1440))
     assert(info.results.every(r=>!r.error&&r.to-r.from>.5&&r.frames>0)&&info.results.at(-1).ended)
     out[basename(file)]=info
     await page.close()
   }
   process.stdout.write(JSON.stringify(out))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only',action='store_true')
    opts = parser.parse_args()
    base = HERE
    frames = base/"frames"
    source = probe(REF)
    source["checksums"] = audio(REF)
    require((source["video"]["width"], source["video"]["height"]) == (1440, 1440), "Expected archived 1440x1440 square film")
    source["active_y"] = window(REF,1440)
    require(source["active_y"] == [332,1108] and source["audio"]["codec_name"] == "aac"
            and source["video"]["nb_frames"] == str(FRAMES), source)
    if not opts.verify_only:
        require(sorted(f.name for f in frames.glob("[0-9][0-9][0-9][0-9].jpg")) ==
                [f"{i:04d}.jpg" for i in range(FRAMES)], "Expected frames 0000.jpg to 0385.jpg")
        first = probe(frames/"0000.jpg")["video"]
        require((first["width"],first["height"]) == (1440,776), "Q shot must be 1440x776")
        print("Input", first["width"], first["height"], flush=True)
    report = {"reference":source, "movies":{}}
    with tempfile.TemporaryDirectory(dir=base,prefix="mux-") as tmp:
        files = []
        for suffix,height in [("",1440),("-Wide",776)]:
            file = (base if opts.verify_only else Path(tmp))/(NAME+suffix+".mp4")
            if not opts.verify_only:
                encode(frames,file,height,source["active_y"][0])
            report["movies"][file.name]=verify(file,height,source)
            files.append(file)
            print(file.name, file.stat().st_size, "bytes, full decode and audio match", flush=True)
        report["chrome"] = json.loads(subprocess.check_output(["node","-e",CHROME,*files],
                                     cwd=ROOT,timeout=90))
        if not opts.verify_only:
            for file in files:
                file.replace(base/file.name)
        (base/"verified.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("Offline playback passed; see",base/"verified.json")


if __name__ == "__main__":
    main()
