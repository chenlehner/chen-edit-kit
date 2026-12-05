"""Safe-zone check for a rendered 1080x1920 video (made with any tool: HyperFrames, Remotion, ffmpeg).

Reads every word on screen with macOS's built-in text recogniser (Vision), then flags any text
that sits where YouTube, Instagram or TikTok put their buttons, name, title or the phone's camera.
Zones come from zones.json beside this file (see SAFE-ZONES.md).

Usage (after running setup.sh once; macOS only). PYTHON is the file .venv/bin/python inside
this safe-zones folder, and safezone.py is this file; give both with their full path when you
run the check from another folder.
  PYTHON safezone.py VIDEO.mp4 [--profile organic|ads] [--fps 2] [--out DIR] [--text-out FILE]
  PYTHON safezone.py --overlay [--profile organic]   # writes overlay-<profile>.png

It always writes DIR/safezone-sheet.png, whether the video passes or not: frames from across
the video with the zones drawn on, and every flagged word boxed in red. DIR is a new folder
beside the video, named after it and ending in _safezone, unless you give --out.
--text-out FILE also saves every piece of text it read, with its time, as JSON (the templates'
verify.py uses this to search the on-screen words).
Exit code 1 if any text is in a no-go zone. Look at the sheet as well as the count: the check
reads text only, so faces and pictures in the covered areas are yours to spot.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920


def load(profile):
    z = json.loads((HERE / 'zones.json').read_text())['profiles'][profile]
    return z


def no_go(z):
    """List of (name, x0, y0, x1, y1) rectangles where text must not be."""
    t = z['text']
    r = [('top: status bar, camera, search/menu', 0, 0, W, t['y0']),
         ('bottom: name, title, sound, progress bar', 0, t['y1'], W, H),
         ('left edge: cropped on phones', 0, 0, t['x0'], H),
         ('right edge: cropped on phones', t['x1'], 0, W, H)]
    rr = z.get('right_rail')
    if rr:
        r.append(('right rail: like/comment/share buttons', rr['x0'], rr['y0'], W, rr['y1']))
    return r


def read_text(png):
    import Vision, Quartz
    from Foundation import NSURL
    url = NSURL.fileURLWithPath_(png)
    req = Vision.VNRecognizeTextRequest.alloc().init()
    req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    req.setUsesLanguageCorrection_(False)
    req.setMinimumTextHeight_(0.008)
    h = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, None)
    ok, err = h.performRequests_error_([req], None)
    out = []
    for obs in (req.results() or []):
        cand = obs.topCandidates_(1)
        if not cand: continue
        c = cand[0]
        if c.confidence() < 0.3: continue
        b = obs.boundingBox()  # normalised, origin bottom-left
        x0 = b.origin.x * W; x1 = (b.origin.x + b.size.width) * W
        y1 = (1 - b.origin.y) * H; y0 = (1 - b.origin.y - b.size.height) * H
        out.append((str(c.string()), x0, y0, x1, y1))
    return out


def overlaps(box, rect, tol=4):
    _, x0, y0, x1, y1 = box
    _, rx0, ry0, rx1, ry1 = rect
    return min(x1, rx1) - max(x0, rx0) > tol and min(y1, ry1) - max(y0, ry0) > tol


def draw_zones(img, z):
    ov = img.copy()
    for _, x0, y0, x1, y1 in no_go(z):
        cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), (60, 60, 220), -1)
    img[:] = cv2.addWeighted(ov, 0.35, img, 0.65, 0)
    colours = {'headline': (40, 180, 40), 'stage': (200, 140, 30), 'captions': (30, 160, 230)}
    for name, b in z['bands'].items():
        cv2.rectangle(img, (b['x0'], b['y0']), (b['x1'], b['y1']), colours.get(name, (255, 255, 255)), 3)
        cv2.putText(img, name, (b['x0'] + 8, b['y0'] + 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, colours.get(name, (255, 255, 255)), 2)
    return img


def overlay_png(profile):
    z = load(profile)
    img = np.zeros((H, W, 4), np.uint8)
    for _, x0, y0, x1, y1 in no_go(z):
        img[int(y0):int(y1), int(x0):int(x1)] = (60, 60, 220, 110)
    colours = {'headline': (40, 180, 40, 255), 'stage': (200, 140, 30, 255), 'captions': (30, 160, 230, 255)}
    for name, b in z['bands'].items():
        cv2.rectangle(img, (b['x0'], b['y0']), (b['x1'], b['y1']), colours[name], 3)
        cv2.putText(img, name, (b['x0'] + 8, b['y0'] + 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, colours[name], 2)
    p = HERE / f'overlay-{profile}.png'
    cv2.imwrite(str(p), img)
    print(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video', nargs='?')
    ap.add_argument('--profile', default='organic', choices=['organic', 'ads'])
    ap.add_argument('--fps', type=float, default=2)
    ap.add_argument('--out')
    ap.add_argument('--text-out')
    ap.add_argument('--overlay', action='store_true')
    a = ap.parse_args()
    if a.overlay:
        return overlay_png(a.profile)
    if not a.video:
        print(__doc__)
        sys.exit(0)
    if not os.path.exists(a.video):
        sys.exit(f'Video not found: {a.video}')
    z = load(a.profile)
    zones = no_go(z)
    out = Path(a.out or Path(a.video).with_suffix('').as_posix() + '_safezone')
    tmp = tempfile.mkdtemp()
    try:
        code = check(a, z, zones, out, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(code)


def check(a, z, zones, out, tmp):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps={a.fps},scale={W}:{H}', f'{tmp}/f_%05d.png'])
    frames = sorted(os.listdir(tmp))
    if r.returncode or not frames:
        print(f'safe zones: could not read any frames from {a.video}. Nothing was checked and no sheet was written.')
        return 2
    hits = {}     # (zone, text) -> [times]
    flagged = {}  # frame index -> [(box, zone)]
    seen = []     # every piece of text read: {"t", "text", "box"}
    for i, f in enumerate(frames):
        t = round(i / a.fps, 2)
        for box in read_text(f'{tmp}/{f}'):
            seen.append({'t': t, 'text': box[0], 'box': [round(v) for v in box[1:]]})
            for zr in zones:
                if overlaps(box, zr):
                    flagged.setdefault(i, []).append((box, zr[0]))
                    hits.setdefault((zr[0], box[0]), []).append(t)
                    break
    if not hits:
        print(f'safe zones ({a.profile}): clear, {len(frames)} frames read')
    else:
        print(f'safe zones ({a.profile}): {len(hits)} text items in no-go zones')
        for (zone, text), ts in sorted(hits.items(), key=lambda k: k[1][0]):
            print(f'  {ts[0]:>6.1f}-{ts[-1]:.1f}s  [{zone}]  "{text}"')
    if a.text_out:
        Path(a.text_out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.text_out).write_text(json.dumps({'video': a.video, 'fps': a.fps, 'frames': len(frames), 'text': seen}))
    # The sheet is written every time: up to 12 frames with the zones drawn on. Flagged frames
    # go in first (spread across the clip); the rest are spread evenly across the whole video.
    bad_ix = sorted(flagged)
    pick = set(bad_ix[:: max(1, -(-len(bad_ix) // 12))][:12])
    n = len(frames)
    for k in range(12):
        if len(pick) >= min(12, n): break
        pick.add(min(n - 1, round((k + 0.5) * n / 12)))
    for i in range(n):  # a very short video: top up with whatever frames are left
        if len(pick) >= min(12, n): break
        pick.add(i)
    tiles = []
    for i in sorted(pick):
        img = cv2.imread(f'{tmp}/{frames[i]}')
        draw_zones(img, z)
        for (text, x0, y0, x1, y1), _ in flagged.get(i, []):
            cv2.rectangle(img, (int(x0), int(y0)), (int(x1), int(y1)), (0, 0, 255), 6)
        cv2.putText(img, f'{i / a.fps:.1f}s', (20, H - 30), cv2.FONT_HERSHEY_SIMPLEX, 2.4, (255, 255, 255), 6)
        tiles.append(cv2.resize(img, (360, 640)))
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
    out.mkdir(parents=True, exist_ok=True)  # made only now, so a failed run leaves no empty folder
    cv2.imwrite(str(out / 'safezone-sheet.png'), np.vstack(rows))
    print(f'sheet: {out / "safezone-sheet.png"}')
    return 1 if hits else 0


if __name__ == '__main__':
    main()
