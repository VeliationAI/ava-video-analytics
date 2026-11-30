"""Draw AVA boxes and action labels onto a short clip and write a preview."""

import csv
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import cv2
import imageio_ffmpeg

VIDEO_ID = "zlVkeKC6Ha8"
START = 1017
DURATION = 10
OUT_FPS = 8
SRC = Path(r"C:\Users\akhil\AppData\Local\Temp\ava-preview") / f"{VIDEO_ID}.mp4"
ANN = Path(__file__).resolve().parent / "annotations"
OUT_DIR = Path(__file__).resolve().parent / "preview"
OUT = OUT_DIR / "ava_how_it_works.mp4"

NAMES = {}
text = (ANN / "ava_action_list_v2.2.pbtxt").read_text(encoding="utf-8")
for block in re.findall(r"label\s*\{(.*?)\}", text, flags=re.S):
    name = re.search(r'name:\s*"([^"]+)"', block).group(1)
    label_id = int(re.search(r"label_id:\s*(\d+)", block).group(1))
    short = name.split("(")[0].strip()
    NAMES[label_id] = short

# person -> list of (timestamp, box, actions)
tracks = defaultdict(list)
with (ANN / "ava_train_v2.2.csv").open(encoding="utf-8") as handle:
    for row in csv.reader(handle):
        if row[0] != VIDEO_ID:
            continue
        ts = int(row[1])
        if ts < START - 1 or ts > START + DURATION + 1:
            continue
        box = tuple(float(v) for v in row[2:6])
        action = int(row[6])
        person = int(row[7])
        tracks[person].append((ts, box, action))

# collapse to one box + action set per timestamp
clean = {}
for person, rows in tracks.items():
    by_ts = defaultdict(lambda: {"box": None, "actions": []})
    for ts, box, action in rows:
        by_ts[ts]["box"] = box
        if action not in by_ts[ts]["actions"]:
            by_ts[ts]["actions"].append(action)
    clean[person] = sorted(by_ts.items())

COLORS = [
    (80, 180, 255),
    (120, 220, 140),
    (255, 170, 70),
    (200, 140, 255),
    (255, 120, 140),
    (255, 220, 90),
]


def box_at(samples, t):
    """Linearly interpolate a box; hold labels from the nearest earlier keyframe."""
    if not samples:
        return None
    if t <= samples[0][0]:
        ts, info = samples[0]
        if abs(t - ts) > 1.05:
            return None
        return info["box"], info["actions"]
    if t >= samples[-1][0]:
        ts, info = samples[-1]
        if abs(t - ts) > 1.05:
            return None
        return info["box"], info["actions"]
    for i in range(len(samples) - 1):
        t0, a = samples[i]
        t1, b = samples[i + 1]
        if t0 <= t <= t1:
            if t1 - t0 > 2.5:
                nearest = a if (t - t0) <= (t1 - t) else b
                return nearest["box"], nearest["actions"]
            span = t1 - t0
            w = 0 if span == 0 else (t - t0) / span
            box = tuple(a["box"][k] * (1 - w) + b["box"][k] * w for k in range(4))
            actions = a["actions"] if w < 0.5 else b["actions"]
            return box, actions
    return None


def label_text(actions):
    pose = [a for a in actions if a in {11, 12, 14}]
    rest = [a for a in actions if a not in {11, 12, 14}]
    ordered = pose + rest
    return " · ".join(NAMES.get(a, str(a)) for a in ordered[:4])


def draw_label(frame, x1, y1, x2, text, color):
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.45
    (tw, th), _ = cv2.getTextSize(text, font, scale, 1)
    x = max(4, min(x1 + 4, frame.shape[1] - tw - 10))
    y = y1 + th + 10
    if y > frame.shape[0] - 8:
        y = frame.shape[0] - 8
    cv2.rectangle(frame, (x - 3, y - th - 5), (x + tw + 4, y + 4), (16, 16, 16), -1)
    cv2.putText(frame, text, (x, y), font, scale, color, 1, cv2.LINE_AA)


def draw(frame, t):
    height, width = frame.shape[:2]
    for person, samples in clean.items():
        found = box_at(samples, t)
        if not found:
            continue
        box, actions = found
        x1, y1, x2, y2 = box
        p1 = (int(x1 * width), int(y1 * height))
        p2 = (int(x2 * width), int(y2 * height))
        color = COLORS[person % len(COLORS)]
        cv2.rectangle(frame, p1, p2, color, 2)
        draw_label(frame, p1[0], p1[1], p2[0], label_text(actions), color)
    clock = f"t = {t:.1f}s   labels refresh each second"
    (tw, th), _ = cv2.getTextSize(clock, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
    cv2.rectangle(frame, (8, 8), (16 + tw, 16 + th), (16, 16, 16), -1)
    cv2.putText(frame, clock, (12, 12 + th), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (240, 240, 240), 1, cv2.LINE_AA)
    return frame


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(SRC))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("src", width, height, "fps", fps, "people", len(clean))

    frames = []
    steps = int(DURATION * OUT_FPS)
    for i in range(steps):
        t = START + i / OUT_FPS
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            print("stopped at", t)
            break
        drawn = draw(frame, t)
        frames.append(drawn)
        if i in {0, steps // 2, steps - 1}:
            cv2.imwrite(str(OUT_DIR / f"frame_{i:03d}.jpg"), drawn)
    cap.release()

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{width}x{height}", "-r", str(OUT_FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(OUT),
    ]
    proc = subprocess.run(cmd, input=b"".join(f.tobytes() for f in frames), capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.decode("utf-8", "replace")[-2000:])
    print("frames", len(frames), "out", OUT, "bytes", OUT.stat().st_size)


if __name__ == "__main__":
    main()
