"""Cut the webcam picture and the voice for one Short out of a longer recording.

Built by Chen Lehner. Needs ffmpeg. Settings are in config.json (next to this file):
  source                the recording, for example "src/recording.mp4"
  camera_crop           where the camera sits in the recording, as [x, y, width, height],
                        or "full" when the whole picture is the camera
  silence_db            how quiet counts as a pause (default -38; use a lower number such as
                        -48 for a quiet speaker, or speech gets cut)
  silence_seconds       how long a pause must be before it is tightened (default 0.3)
  mic_left_minus_right  off by default. Turn it on only when a call recording has the other
                        person on both sound channels and your mic on the left one: it keeps
                        left minus right, which removes the other person's voice.
  noise_reduction       light hiss removal on the voice (default on)

Usage: python3 cut.py <short-id>
  Reads the keep ranges for <short-id> from shorts/specs.json: a list of [start, end] in
  seconds of the recording, joined in the order you list them. A short can also be written as
  {"keep": [[start, end], ...], "silence_db": -48} to set the pause level for that short only.
  Pauses inside each range are tightened, every piece is levelled, and the voice is set to
  -14 LUFS (two-pass).
  Writes <short-id>/assets/cam.mp4 (picture only, 1080x608), <short-id>/assets/voice.wav
  and work/<short-id>/report.json.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FPS = 30
CAM_W, CAM_H = 1080, 608  # shared/lib.js expects this size


def run(*a):
    return subprocess.run(list(a), capture_output=True, text=True)


def main(sid):
    os.chdir(ROOT)
    cfg = json.load(open("config.json"))
    src = cfg["source"]
    if not os.path.exists(src):
        raise SystemExit(f"Recording not found: {src}. Put it there or change \"source\" in config.json.")
    specs = json.load(open("shorts/specs.json"))
    if sid not in specs:
        raise SystemExit(f"No keep ranges for \"{sid}\" in shorts/specs.json. It has: {', '.join(specs)}")
    spec = specs[sid]
    keep = spec["keep"] if isinstance(spec, dict) else spec
    sil_db = (spec.get("silence_db") if isinstance(spec, dict) else None) or cfg.get("silence_db", -38)
    sil_d = cfg.get("silence_seconds", 0.3)
    work = f"work/{sid}"
    os.makedirs(work, exist_ok=True)
    os.makedirs(f"{sid}/assets", exist_ok=True)

    # the voice as one channel: plain mix, or left minus right for the call-recording case
    mono = "pan=mono|c0=c0-c1" if cfg.get("mic_left_minus_right") else "aformat=channel_layouts=mono"

    # picture size, and the camera box
    pr = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
             "-of", "csv=p=0", src).stdout.strip().split(",")
    vw, vh = int(pr[0]), int(pr[1])
    crop = cfg.get("camera_crop", "full")
    x, y, w, h = (0, 0, vw, vh) if crop == "full" else crop
    if x + w > vw or y + h > vh:
        raise SystemExit(f"camera_crop {crop} does not fit inside the {vw}x{vh} recording. Fix it in config.json.")
    # trim the box to 16:9 around its centre so the face is never stretched
    if w * 9 > h * 16:
        nw = h * 16 // 9
        x, w = x + (w - nw) // 2, nw
    elif w * 9 < h * 16:
        nh = w * 9 // 16
        y, h = y + (h - nh) // 2, nh

    # a small sound-only copy of the recording, used to find pauses and measure levels
    a16 = "work/source16.wav"
    if not os.path.exists(a16) or os.path.getmtime(a16) < max(os.path.getmtime(src), os.path.getmtime("config.json")):
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", src, "-vn", "-af", mono,
                        "-ar", "16000", a16], check=True)

    # 1. keep ranges -> tighten the pauses inside each -> pieces on the new timeline
    total = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a16).stdout)
    segs, t = [], 0.0
    for a, b in keep:
        b = min(b, total)  # a range may run past the end of the recording
        if b <= a:
            raise SystemExit(f"Keep range [{a}, {b}] starts after the recording ends ({total:.1f}s).")
        r = run("ffmpeg", "-nostdin", "-ss", str(a), "-to", str(b), "-i", a16, "-af",
                f"highpass=f=80,silencedetect=n={sil_db}dB:d={sil_d}", "-f", "null", "-").stderr
        st = [float(v) + a for v in re.findall(r"silence_start: ([\d.]+)", r)]
        en = [float(v) + a for v in re.findall(r"silence_end: ([\d.]+)", r)]
        parts, cur = [], a
        for i, s0 in enumerate(st):
            e0 = en[i] if i < len(en) else b
            if s0 > cur + 0.05:
                parts.append((cur, min(b, s0 + 0.14)))
            cur = max(cur, e0 - 0.12)
        if b - cur > 0.05:
            parts.append((cur, b))
        for p, q in parts:
            p, q = round(p * FPS) / FPS, round(q * FPS) / FPS
            if q - p < 0.1:
                continue
            segs.append((p, q, t))
            t += q - p
    if not segs:
        raise SystemExit("Nothing left to keep. Check the ranges in shorts/specs.json and silence_db in config.json.")

    # 2. level every piece toward the same loudness (pieces can come from minutes apart)
    def lufs(a, b):
        r = run("ffmpeg", "-nostdin", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", a16, "-af",
                "highpass=f=80,ebur128", "-f", "null", "-").stderr
        try:
            v = float(r[r.rfind("Summary:"):].split("I:")[1].split("LUFS")[0])
        except Exception:
            v = None
        return v if v is not None and v > -60 else None
    levels = [lufs(p, q) for p, q, _ in segs]
    ok = [v for v in levels if v is not None]
    g0 = -24 - (sum(ok) / len(ok)) if ok else 0.0

    # 3. one pass: frame-accurate trims of picture and sound, joined
    fp, lab = [], []
    for i, (p, q, _) in enumerate(segs):
        v = levels[i] if q - p >= 0.8 else None
        g = g0 + (max(-6, min(6, -24 - v - g0)) if v is not None else 0)
        fp.append(f"[0:v]trim={p:.4f}:{q:.4f},setpts=PTS-STARTPTS,fps={FPS},crop={w}:{h}:{x}:{y},"
                  f"scale={CAM_W}:{CAM_H}:flags=lanczos,setsar=1[v{i}]")
        fp.append(f"[0:a]{mono},atrim={p:.4f}:{q:.4f},asetpts=PTS-STARTPTS,aresample=48000,volume={g:.2f}dB,"
                  f"afade=t=in:d=0.015,afade=t=out:st={max(0, q - p - 0.025):.3f}:d=0.025[a{i}]")
        lab.append(f"[v{i}][a{i}]")
    fp.append("".join(lab) + f"concat=n={len(segs)}:v=1:a=1[cam][ar]")
    clean = "afftdn=nr=10:nf=-50:tn=1," if cfg.get("noise_reduction", True) else ""
    fp.append(f"[ar]highpass=f=80,highpass=f=80,{clean}aformat=channel_layouts=stereo[aout]")
    open(f"{work}/graph.txt", "w").write(";".join(fp))
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", src, "-filter_complex_script",
                    f"{work}/graph.txt", "-map", "[cam]", "-map", "[aout]", "-c:v", "libx264", "-crf", "14",
                    "-preset", "fast", "-c:a", "pcm_s16le", f"{work}/cam.mov"], check=True)

    # 4. voice to -14 LUFS (measure, then set), with a limiter; picture saved without sound
    r = run("ffmpeg", "-nostdin", "-i", f"{work}/cam.mov", "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
    m = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", f"{work}/cam.mov", "-vn", "-af",
                    f"aresample=192000,{ln},alimiter=limit=0.7:level=false,aresample=48000",
                    "-c:a", "pcm_s16le", f"{sid}/assets/voice.wav"], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", f"{work}/cam.mov", "-an",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p",
                    f"{sid}/assets/cam.mp4"], check=True)
    json.dump({"dur": t, "segments": segs, "camera_box": [x, y, w, h]}, open(f"{work}/report.json", "w"), indent=1)
    print(f"{sid}: {t:.2f}s, {len(segs)} pieces -> {sid}/assets/cam.mp4 and voice.wav")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    main(sys.argv[1])
