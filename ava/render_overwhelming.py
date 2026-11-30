"""Build a dense multi-scene preview from the busiest AVA training seconds."""

import csv
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import cv2
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
SRC_DIR = Path(r"C:\Users\akhil\AppData\Local\Temp\ava-preview")
OUT_DIR = ROOT / "preview"
OUT = OUT_DIR / "overwhelming.mp4"
OUT_W, OUT_H = 960, 540
FPS = 10
SHOT_SECONDS = 3.2

# video id, a known dense second, short scene name
SEEDS = [
    ("rUYsoIIE37A", 1574, "Party"),
    ("xO4ABy2iOQA", 1635, "Board game"),
    ("3IOE-Q3UWdA", 1627, "Ride"),
    ("KIy2a-nejxg", 1374, "Group"),
]

NAMES = {}
text = (ROOT / "annotations" / "ava_action_list_v2.2.pbtxt").read_text(encoding="utf-8")
for block in re.findall(r"label\s*\{(.*?)\}", text, flags=re.S):
    name = re.search(r'name:\s*"([^"]+)"', block).group(1)
    label_id = int(re.search(r"label_id:\s*(\d+)", block).group(1))
    NAMES[label_id] = name.split("(")[0].strip()

COLORS = [
    (80, 190, 255),
    (90, 220, 140),
    (70, 170, 255),
    (255, 150, 90),
    (210, 140, 255),
    (255, 120, 150),
    (255, 220, 80),
    (120, 230, 230),
    (180, 180, 255),
    (140, 255, 180),
]


def load_video(video_id):
    """person -> sorted (ts, box, actions)."""
    by_person = defaultdict(lambda: defaultdict(lambda: {"box": None, "actions": []}))
    with (ROOT / "annotations" / "ava_train_v2.2.csv").open(encoding="utf-8") as handle:
        for row in csv.reader(handle):
            if row[0] != video_id:
                continue
            ts = int(row[1])
            person = int(row[7])
            slot = by_person[person][ts]
            slot["box"] = tuple(float(v) for v in row[2:6])
            action = int(row[6])
            if action not in slot["actions"]:
                slot["actions"].append(action)
    tracks = {person: sorted(times.items()) for person, times in by_person.items()}
    return tracks


def box_at(samples, t):
    if not samples:
        return None
    if t <= samples[0][0]:
        ts, info = samples[0]
        return info if abs(t - ts) <= 1.05 else None
    if t >= samples[-1][0]:
        ts, info = samples[-1]
        return info if abs(t - ts) <= 1.05 else None
    for i in range(len(samples) - 1):
        t0, a = samples[i]
        t1, b = samples[i + 1]
        if t0 <= t <= t1:
            if t1 == t0 or t1 - t0 > 2.5:
                return a if (t - t0) <= (t1 - t) else b
            w = (t - t0) / (t1 - t0)
            box = tuple(a["box"][k] * (1 - w) + b["box"][k] * w for k in range(4))
            actions = a["actions"] if w < 0.5 else b["actions"]
            return {"box": box, "actions": actions}
    return None


def people_at(tracks, t):
    found = []
    for person, samples in tracks.items():
        info = box_at(samples, t)
        if info:
            found.append((person, info))
    return found


def fit(frame):
    height, width = frame.shape[:2]
    scale = min(OUT_W / width, OUT_H / height)
    resized = cv2.resize(frame, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)
    canvas = __import__("numpy").zeros((OUT_H, OUT_W, 3), dtype=frame.dtype)
    y = (OUT_H - resized.shape[0]) // 2
    x = (OUT_W - resized.shape[1]) // 2
    canvas[y : y + resized.shape[0], x : x + resized.shape[1]] = resized
    return canvas, scale, x, y


def short_label(actions):
    pose = [a for a in actions if a in {11, 12, 14, 4, 8, 10, 13}]
    rest = [a for a in actions if a not in set(pose)]
    chosen = (pose + rest)[:2]
    return " ".join(NAMES.get(a, str(a)) for a in chosen)


def draw_scene(frame, tracks, t, title):
    canvas, scale, ox, oy = fit(frame)
    src_h, src_w = frame.shape[:2]
    people = people_at(tracks, t)
    acts = []
    for person, info in people:
        x1, y1, x2, y2 = info["box"]
        p1 = (int(ox + x1 * src_w * scale), int(oy + y1 * src_h * scale))
        p2 = (int(ox + x2 * src_w * scale), int(oy + y2 * src_h * scale))
        color = COLORS[person % len(COLORS)]
        cv2.rectangle(canvas, p1, p2, color, 2)
        bw, bh = p2[0] - p1[0], p2[1] - p1[1]
        if bw > 70 and bh > 36:
            label = short_label(info["actions"])
            cv2.putText(canvas, label, (p1[0] + 3, min(p2[1] - 6, p1[1] + 16)), cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)
        acts.extend(info["actions"])
    unique = []
    for action in acts:
        name = NAMES.get(action, str(action))
        if name not in unique:
            unique.append(name)
    header = f"{title}    {len(people)} people    {len(acts)} labels"
    cv2.rectangle(canvas, (0, 0), (OUT_W, 36), (12, 12, 12), -1)
    cv2.putText(canvas, header, (14, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (245, 245, 245), 1, cv2.LINE_AA)
    footer = "  ".join(unique[:12])
    cv2.rectangle(canvas, (0, OUT_H - 32), (OUT_W, OUT_H), (12, 12, 12), -1)
    cv2.putText(canvas, footer, (12, OUT_H - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (230, 230, 230), 1, cv2.LINE_AA)
    return canvas, len(people), len(acts)


def title_card(line1, line2):
    import numpy as np

    canvas = np.zeros((OUT_H, OUT_W, 3), dtype="uint8")
    canvas[:] = (16, 16, 16)
    cv2.putText(canvas, line1, (48, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.15, (245, 245, 245), 2, cv2.LINE_AA)
    cv2.putText(canvas, line2, (48, 310), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (190, 190, 190), 1, cv2.LINE_AA)
    return canvas


def read_span(cap, start, seconds):
    frames = []
    cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, int(round(src_fps / FPS)))
    need = int(seconds * FPS)
    grabbed = 0
    while len(frames) < need:
        ok, frame = cap.read()
        if not ok:
            break
        if grabbed % step == 0:
            frames.append(frame)
        grabbed += 1
    return frames


def choose_start(tracks, seed):
    """A 3-second run near the seed where several people stay visible."""
    best = None
    for start in range(seed - 4, seed + 5):
        counts = [len(people_at(tracks, start + dt)) for dt in (0, 1, 2)]
        if min(counts) < 4:
            continue
        score = sum(counts)
        if best is None or score > best[0]:
            best = (score, start, counts)
    if best:
        return best[1]
    return seed


def resolve_start_seconds(path, wanted):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    count = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    duration = count / fps if fps else 0
    cap.release()
    if wanted + 4 < duration:
        return wanted
    shifted = wanted - 902
    if shifted >= 0 and shifted + 4 < duration:
        return shifted
    return None


def encode(frames, path):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(path),
    ]
    raw = b"".join(frame.tobytes() for frame in frames)
    proc = subprocess.run(cmd, input=raw, capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.decode("utf-8", "replace")[-2000:])


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    montage = []
    montage.extend([title_card("1,105,692 labels", "80 actions  ·  every person  ·  every second")] * int(1.6 * FPS))

    for video_id, seed, title in SEEDS:
        path = SRC_DIR / f"{video_id}.mp4"
        tracks = load_video(video_id)
        start = choose_start(tracks, seed)
        file_start = resolve_start_seconds(path, start)
        print(video_id, "label_t", start, "file_t", file_start, "people", len(people_at(tracks, start)))
        if file_start is None:
            print("  skip, timestamp outside file")
            continue
        cap = cv2.VideoCapture(str(path))
        raw_frames = read_span(cap, file_start, SHOT_SECONDS)
        cap.release()
        if len(raw_frames) < FPS:
            print("  skip, short read", len(raw_frames))
            continue
        shot = []
        for i, raw in enumerate(raw_frames):
            t = start + i / FPS
            drawn, n_people, n_labels = draw_scene(raw, tracks, t, title)
            shot.append(drawn)
        montage.extend(shot)
        still = shot[len(shot) // 2]
        cv2.imwrite(str(OUT_DIR / f"{title.lower().replace(' ', '-')}.jpg"), still)
        # A single-scene clip so each example can be opened on its own.
        encode(shot, OUT_DIR / f"{title.lower().replace(' ', '-')}.mp4")
        print("  frames", len(shot), "people_mid", n_people, "labels_mid", n_labels)

    montage.extend([title_card("Same second. Many actions.", "Pose, then who they talk to, then what they hold.")] * int(1.6 * FPS))
    encode(montage, OUT)
    print("montage", len(montage), "bytes", OUT.stat().st_size)


if __name__ == "__main__":
    main()
