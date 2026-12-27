#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小火車排排坐 — 故事影片生成（MiniMax-H3，國內版 v2）
- 一個故事生一段影片（同一角色/背景/光線天生連續），之後用 extract_frames.py 抽 4 格做卡。
- key 由 .minimax_h3.key 讀取（gitignore *.key），經臨時 curl config（-K）傳，唔會出現喺程序參數。
- 影片存 img/_video/<id>.mp4（gitignore **/img/_*）；已有就跳過。
用法：  python3 gen_video_h3.py road          # 生 road
        python3 gen_video_h3.py road --force  # 重生
"""
import os, sys, json, time, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VID_DIR = os.path.join(HERE, "img", "_video")
KEY_FILE = os.path.join(HERE, ".minimax_h3.key")
BASE = os.environ.get("MINIMAX_BASE", "https://api.minimaxi.com")

STYLE = (" Realistic, true-to-life, bright natural daylight, warm vibrant colours, clean uncluttered scene, "
         "suitable as a learning picture for young kids. Fixed camera, no camera cuts, full body always visible. "
         "No text, no letters, no subtitles, no watermark.")

STORIES = {
    "road": (
        "Camera on the sidewalk, behind and slightly to the side of the child, looking across a quiet city road with a "
        "clear white zebra crossing that extends away from the camera to the far sidewalk. "
        "An East Asian Chinese little boy about 5 years old (short black hair, yellow T-shirt, blue shorts, small red backpack) "
        "stands ON THE PAVEMENT / SIDEWALK, behind the kerb, facing the far side of the road, seen from a three-quarter back view. "
        "A pedestrian traffic light on the far side is clearly visible and shows a RED standing man; the boy waits patiently on the sidewalk. "
        "Then the pedestrian light turns GREEN walking man. The boy turns his head to look LEFT, then turns his head to look RIGHT. "
        "Then he steps off the kerb onto the zebra crossing and walks forward, AWAY from the camera, across the road towards the far sidewalk. "
        "No moving cars on the road."
    ),
}


def load_key():
    with open(KEY_FILE) as f:
        return f.read().strip()


def curl(args, key, data=None):
    """叫 curl；Authorization header 放喺臨時 config 檔。回傳 stdout 文字。"""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cfg") as cfg:
        cfg.write('header = "Authorization: Bearer %s"\n' % key)
        cfg.write('header = "Content-Type: application/json"\n')
        cfg_path = cfg.name
    os.chmod(cfg_path, 0o600)
    try:
        cmd = ["curl", "-sS", "--max-time", "120", "-K", cfg_path] + args
        if data is not None:
            cmd += ["--data-binary", "@-"]
        r = subprocess.run(cmd, input=data, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("curl failed: " + r.stderr.strip())
        return r.stdout
    finally:
        os.unlink(cfg_path)


def submit(key, prompt, duration, resolution, ratio):
    body = {"model": "MiniMax-H3",
            "content": [{"type": "text", "text": prompt + STYLE}],
            "duration": duration, "resolution": resolution, "ratio": ratio}
    out = curl(["-X", "POST", BASE + "/v2/video_generation"], key, json.dumps(body))
    j = json.loads(out)
    tid = j.get("task_id") or (j.get("data") or {}).get("task_id") or (j.get("task") or {}).get("id")
    if not tid:
        raise RuntimeError("submit 失敗：" + out[:500])
    return tid


def poll(key, tid, every=15, limit=1800):
    t0 = time.time()
    while time.time() - t0 < limit:
        out = curl([BASE + "/v2/query/video_generation/" + tid], key)
        j = json.loads(out)
        task = j.get("task") or j.get("data") or j
        status = str(task.get("status", "")).lower()
        print("  [%3ds] %s" % (time.time() - t0, status or out[:200]), flush=True)
        if status in ("success", "succeeded", "completed"):
            url = (task.get("content") or {}).get("url") or task.get("url")
            if not url:
                raise RuntimeError("成功但冇 url：" + out[:500])
            return url
        if status in ("fail", "failed", "error", "cancelled"):
            raise RuntimeError("生成失敗：" + out[:500])
        time.sleep(every)
    raise RuntimeError("等太耐，task_id=" + tid)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in STORIES:
        sys.exit("用法：python3 gen_video_h3.py <%s> [--force]" % "|".join(STORIES))
    sid = sys.argv[1]
    os.makedirs(VID_DIR, exist_ok=True)
    dst = os.path.join(VID_DIR, sid + ".mp4")
    if os.path.exists(dst) and "--force" not in sys.argv:
        print("已有", dst, "（用 --force 重生）")
        return
    key = load_key()
    tid = submit(key, STORIES[sid], duration=10, resolution="768P", ratio="16:9")
    print("task_id:", tid, flush=True)
    url = poll(key, tid)
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "300", "-o", dst, url])
    if r.returncode != 0:
        sys.exit("下載失敗")
    print("✅ 存咗", dst)


if __name__ == "__main__":
    main()
