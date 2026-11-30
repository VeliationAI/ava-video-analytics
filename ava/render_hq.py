"""Draw AVA labels on higher-resolution YouTube sections."""

import csv
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import cv2
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\akhil\AppData\Local\Temp\ava-preview")
OUT = ROOT / "preview"
FPS = 12

SCENES = [
    {
        "id": "F3dPH6Xqf5M",
        "file": SRC / "F3dPH6Xqf5M-hq.mp4",
        "offset": 986,
        "start": 994,
        "seconds": 6,
        "title": "Dance  1080p",
        "slug": "hq-dance",
    },
    {
        "id": "qpoWHELxL-4",
        "file": SRC / "qpoWHELxL-4-hq.mp4",
        "offset": 1220,
        "start": 1222,
        "seconds": 4,
        "title": "Crowd  720p",
        "slug": "hq-crowd",
    },
    {
        "id": "kLDpP9QEVBs",
        "file": SRC / "kLDpP9QEVBs-hq.mp4",
        "offset": 1284,
        "start": 1285,
        "seconds": 6,
        "title": "Group  720p",
        "slug": "hq-group",
    },
]

NAMES = {}
text = (ROOT / "annotations" / "ava_action_list_v2.2.pbtxt").read_text(encoding="utf-8")
for block in re.findall(r"label\s*\{(.*?)\}", text, flags=re.S):
    name = re.search(r'name:\s*"([^"]+)"', block).group(1)
    label_id = int(re.search(r"label_id:\s*(\d+)", block).group(1))
    NAMES[label_id] = name.split("(")[0].strip()

COLORS = [
    (80, 200, 255),
    (80, 230, 140),
    (255, 160, 70),
    (220, 140, 255),
    (255, 110, 150),
    (255, 220, 80),
    (120, 230, 230),
    (180, 190, 255),
    (160, 255, 180),
    (255, 180, 200),
]


def load(video_id, start, end):
    tracks = defaultdict(list)
    buckets = defaultdict(lambda: {"box": None, "actions": []})
    with (ROOT / "annotations" / "ava_train_v2.2.csv").open(encoding="utf-8") as handle:
        for row in csv.reader(handle):
            if row[0] != video_id:
                continue
            ts = int(row[1])
            if ts < start - 2 or ts > end + 2:
                continue
            person = int(row[7])
            key = (person, ts)
            slot = buckets[key]
            slot["box"] = tuple(float(v) for v in row[2:6])
            action = int(row[6])
            if action not in slot["actions"]:
                slot["actions"].append(action)
    grouped = defaultdict(list)
    for (person, ts), info in buckets.items():
        grouped[person].append((ts, info))
    for person, samples in grouped.items():
        tracks[person] = sorted(samples, key=lambda item: item[0])
    return tracks


def box_at(samples, t):
    if not samples:
        return None
    if t <= samples[0][0] or t >= samples[-1][0]:
        ts, info = samples[0] if t <= samples[0][0] else samples[-1]
        return info if abs(t - ts) <= 1.05 else None
    for i in range(len(samples) - 1):
        t0, a = samples[i]
        t1, b = samples[i + 1]
        if not (t0 <= t <= t1):
            continue
        if t1 - t0 > 2.5:
            return a if (t - t0) <= (t1 - t) else b
        w = 0 if t1 == t0 else (t - t0) / (t1 - t0)
        box = tuple(a["box"][k] * (1 - w) + b["box"][k] * w for k in range(4))
        actions = a["actions"] if w < 0.5 else b["actions"]
        return {"box": box, "actions": actions}
    return None


def short_label(actions):
    pose = [a for a in actions if a in {4, 8, 10, 11, 12, 13, 14}]
    rest = [a for a in actions if a not in set(pose)]
    return " ".join(NAMES.get(a, str(a)) for a in (pose + rest)[:2])


def draw(frame, tracks, t, title):
    height, width = frame.shape[:2]
    scale = height / 480
    thick = max(2, int(round(scale)))
    font = 0.5 * scale
    bar = int(34 * scale)
    people = []
    acts = []
    for person, samples in tracks.items():
        info = box_at(samples, t)
        if not info:
            continue
        people.append((person, info))
        acts.extend(info["actions"])
    for person, info in people:
        x1, y1, x2, y2 = info["box"]
        p1 = (int(x1 * width), int(y1 * height))
        p2 = (int(x2 * width), int(y2 * height))
        color = COLORS[person % len(COLORS)]
        cv2.rectangle(frame, p1, p2, color, thick)
        if p2[0] - p1[0] > 80 * scale:
            label = short_label(info["actions"])
            cv2.putText(
                frame,
                label,
                (p1[0] + 4, min(height - bar - 8, p1[1] + int(18 * scale))),
                cv2.FONT_HERSHEY_SIMPLEX,
                font,
                color,
                max(1, thick - 1),
                cv2.LINE_AA,
            )
    unique = []
    for action in acts:
        name = NAMES.get(action, str(action))
        if name not in unique:
            unique.append(name)
    cv2.rectangle(frame, (0, 0), (width, bar), (12, 12, 12), -1)
    header = f"{title}    {len(people)} people    {len(acts)} labels"
    cv2.putText(frame, header, (12, int(bar * 0.72)), cv2.FONT_HERSHEY_SIMPLEX, font, (245, 245, 245), max(1, thick - 1), cv2.LINE_AA)
    cv2.rectangle(frame, (0, height - bar), (width, height), (12, 12, 12), -1)
    cv2.putText(
        frame,
        "  ".join(unique[:10]),
        (12, height - int(bar * 0.35)),
        cv2.FONT_HERSHEY_SIMPLEX,
        font * 0.85,
        (235, 235, 235),
        max(1, thick - 1),
        cv2.LINE_AA,
    )
    return frame


def read_span(path, file_start, seconds):
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25
    cap.set(cv2.CAP_PROP_POS_MSEC, file_start * 1000)
    step = max(1, int(round(src_fps / FPS)))
    frames = []
    grabbed = 0
    need = int(seconds * FPS)
    while len(frames) < need:
        ok, frame = cap.read()
        if not ok:
            break
        if grabbed % step == 0:
            frames.append(frame)
        grabbed += 1
    cap.release()
    return frames


def encode(frames, path):
    height, width = frames[0].shape[:2]
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{width}x{height}", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(path),
    ]
    proc = subprocess.run(cmd, input=b"".join(frame.tobytes() for frame in frames), capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.decode("utf-8", "replace")[-1500:])


def fit(frame, width=1920, height=1080):
    import numpy as np

    src_h, src_w = frame.shape[:2]
    scale = min(width / src_w, height / src_h)
    resized = cv2.resize(frame, (int(src_w * scale), int(src_h * scale)), interpolation=cv2.INTER_CUBIC)
    canvas = np.zeros((height, width, 3), dtype=frame.dtype)
    y = (height - resized.shape[0]) // 2
    x = (width - resized.shape[1]) // 2
    canvas[y : y + resized.shape[0], x : x + resized.shape[1]] = resized
    return canvas


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    montage = []
    for scene in SCENES:
        tracks = load(scene["id"], scene["start"], scene["start"] + scene["seconds"])
        raw = read_span(scene["file"], scene["start"] - scene["offset"], scene["seconds"])
        drawn = []
        for i, frame in enumerate(raw):
            t = scene["start"] + i / FPS
            drawn.append(draw(frame, tracks, t, scene["title"]))
        if not drawn:
            print("empty", scene["slug"])
            continue
        encode(drawn, OUT / f"{scene['slug']}.mp4")
        still = drawn[len(drawn) // 2]
        cv2.imwrite(str(OUT / f"{scene['slug']}.jpg"), still, [cv2.IMWRITE_JPEG_QUALITY, 92])
        montage.extend(fit(frame) for frame in drawn)
        print(scene["slug"], drawn[0].shape[1], "x", drawn[0].shape[0], "frames", len(drawn), "bytes", (OUT / f"{scene['slug']}.mp4").stat().st_size)
    if montage:
        encode(montage, OUT / "hq-examples.mp4")
        print("montage", (OUT / "hq-examples.mp4").stat().st_size)


if __name__ == "__main__":
    main()
