"""Verify the two decoded Q cuts, dissolves and five independent face tracks."""
import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'output/gray-family-q-rebuild'
NAME = '3WA-Gray-Family-Q'
# Eye or brow details in frame 0 of the 720 x 388 active image. The far-left
# face exits, so its last check must precede its disappearance.
TRACKS = {
    'Abao': ('leftEdge', 90, 152, 49, 53, 40),
    'SecondOne': ('middle', 201, 207, 65, 55, 112),
    'Second': ('middle', 288, 28, 77, 58, 112),
    'MsWei': ('middle', 429, 197, 85, 78, 112),
    'Damin': ('rightEdge', 667, 116, 53, 71, 112),
}


def scan(path, vf):
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
        '-map', '0:v:0', '-vf', vf + ',scale=720:388:flags=area,format=gray',
        '-fps_mode', 'passthrough', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'
    ])
    return np.frombuffer(raw, np.uint8).reshape(-1, 388, 720)


def measure_track(v, intro, spec):
    layer, x, y, w, h, last = spec
    if not (0 <= x <= 720-w and 0 <= y <= 388-h and min(w,h) >= 10
            and 0 < last <= intro['last']):
        raise ValueError(f'Invalid tracking rectangle {spec}')
    template = v[0, y:y+h, x:x+w]
    if template.std() < 6:
        raise ValueError(f'Insufficient tracking detail {spec}')
    dx = intro['dxPerStep'][layer]
    # Use the full horizontal band, not a prediction-centred search that could
    # conceal a layer mismatch. Track every visible frame, including holds.
    top = max(0, y-18)
    bottom = min(388, y+h+18)
    err = []
    for i in range(1, last+1):
        m = cv2.matchTemplate(v[i,top:bottom,:], template, cv2.TM_CCOEFF_NORMED)
        _, score, _, pt = cv2.minMaxLoc(m)
        mx, my = pt[0]-x, pt[1]+top-y
        target = (intro['step'][i] - intro['step'][0]) * dx
        err.append((abs(mx-target), abs(my), score))
    return dict(layer=layer, roi=[x,y,w,h], frame=last, x=mx, y=my,
                target=round(target, 2), match=round(score, 4),
                worstX=round(max(a for a,_,_ in err), 3),
                worstY=max(b for _,b,_ in err),
                minMatch=round(min(c for _,_,c in err), 4))


def inspect(v, cues, tracks):
    if len(v) != cues['source']['frames']:
        raise ValueError(f'Unexpected frame count {len(v)}')
    changes = [cv2.mean(cv2.absdiff(p,q))[0] for p,q in zip(v, v[1:])]
    result = dict(count=len(v), mainCut=int(np.argmax(changes))+1, mix=[], opening={})
    for m in cues['mix']:
        f, g = m['first'], m['last']
        origin = v[f].astype(np.float32)
        delta = v[g]-origin
        length = float((delta*delta).sum())
        if length == 0:
            raise ValueError(f'Identical endpoints at {f} and {g}')
        k = (v[f:g+1]-origin).reshape(g-f+1, -1) @ delta.flatten() / length
        err = float(np.abs(k-np.array(m['incoming'])).max())
        result['mix'].append(dict(first=f, last=g, maxWeightError=err))
    for name, spec in tracks.items():
        result['opening'][name] = measure_track(v, cues['intro'], spec)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roi', action='append', default=[], metavar='NAME:X,Y,W,H[,LAST]',
                        help='Override an eye patch in 720x388 coordinates. Repeat as needed.')
    args = parser.parse_args()
    tracks = TRACKS.copy()
    for setting in args.roi:
        name, _, coords = setting.partition(':')
        if name not in tracks:
            parser.error(f'Choose a name in {list(tracks)}')
        try:
            values = tuple(int(x) for x in coords.split(','))
        except ValueError:
            parser.error('Expected integers for --roi')
        if len(values) not in (4,5):
            parser.error('Use NAME:X,Y,W,H[,LAST]')
        tracks[name] = (tracks[name][0],) + values + (() if len(values)==5 else (tracks[name][-1],))

    cues = json.loads((HERE.parent/'gray-five-q/ref/cues.json').read_text('utf8'))
    square = scan(BASE/(NAME+'.mp4'), 'crop=1440:776:0:332')
    wide = scan(BASE/(NAME+'-Wide.mp4'), 'setsar=1')
    result = inspect(square, cues, tracks)
    result['wide'] = inspect(wide, cues, tracks)
    errors = [cv2.mean(cv2.absdiff(a,b))[0] for a,b in zip(square,wide)]
    result['betweenFilesLumaMAE'] = round(float(np.mean(errors)),4)
    result['worstFrameLumaMAE'] = round(max(errors),4)
    failures = []
    for kind, sample in [('square', result), ('wide', result['wide'])]:
        if sample['mainCut'] != cues['hardCutAt']:
            failures.append(f'{kind}: wrong first cut')
        for mix in sample['mix']:
            if mix['maxWeightError'] >= .014:
                failures.append(f'{kind}: dissolve at {mix["first"]}')
        for name, o in sample['opening'].items():
            if o['worstX'] >= 2 or o['worstY'] > 1 or o['minMatch'] < .90:
                failures.append(f'{kind}: check {name} motion or --roi')
    if result['betweenFilesLumaMAE'] > 1.5 or result['worstFrameLumaMAE'] > 3:
        failures.append('The active pictures differ between versions')
    result['failures'] = failures
    report = json.dumps(result, indent=2)
    print(report)
    (BASE/'timing-verified.json').write_text(report+'\n', encoding='utf8')
    if failures:
        raise SystemExit(', '.join(failures))


if __name__ == '__main__':
    main()
