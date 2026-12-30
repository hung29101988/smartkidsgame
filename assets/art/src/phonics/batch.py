"""batch.py outdir name=words,words ...  : one TTS sentence per batch, then list the spoken pieces."""
import os, re, subprocess, sys, time
T = os.path.expanduser("~/.claude/skills/qwen-tts/scripts/qwen_tts.py")
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for a in sys.argv[2:]:
    n, w = a.split("=", 1)
    ws = w.split(",")
    f = f"{out}/{n}.wav"
    text = "Here are the words. " + " ".join(x.capitalize() + "." for x in ws)
    t = time.time()
    p = subprocess.run([sys.executable, T, text, "-o", f, "--speaker", "aiden", "--language", "english", "--overwrite"], capture_output=True, text=True)
    if p.returncode:
        print(n, "FAIL", p.stderr[-300:]); continue
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    st = [float(x) for x in re.findall(r"silence_start: ([-\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([-\d.]+)", r)]
    seg, pos = [], 0.0
    for i, s in enumerate(st):
        if s - pos > .06: seg.append((round(pos, 2), round(s, 2)))
        pos = en[i] if i < len(en) else dur
    if dur - pos > .06: seg.append((round(pos, 2), round(dur, 2)))
    print(n, f"{time.time()-t:.0f}s dur {dur:.1f} pieces {len(seg)} want {len(ws)+1}", seg, flush=True)
