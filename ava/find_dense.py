"""Find visually dense AVA seconds: many people, many actions, readable boxes."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
names = {}
for line in (ROOT / "ava_file_names_trainval_v2.1.txt").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line or "." not in line:
        continue
    stem, suffix = line.rsplit(".", 1)
    names[stem] = suffix

# (video, ts) -> person -> (box, actions)
frames = defaultdict(lambda: defaultdict(lambda: {"box": None, "actions": set()}))
with (ROOT / "annotations" / "ava_train_v2.2.csv").open(encoding="utf-8") as handle:
    for row in csv.reader(handle):
        vid = row[0]
        if names.get(vid) != "mp4":
            continue
        ts = int(row[1])
        box = tuple(float(v) for v in row[2:6])
        action = int(row[6])
        person = int(row[7])
        slot = frames[(vid, ts)][person]
        slot["box"] = box
        slot["actions"].add(action)

scored = []
for (vid, ts), people in frames.items():
    n = len(people)
    if n < 5:
        continue
    areas = []
    acts = set()
    for info in people.values():
        x1, y1, x2, y2 = info["box"]
        areas.append(max(0.0, x2 - x1) * max(0.0, y2 - y1))
        acts |= info["actions"]
    readable = sum(1 for a in areas if 0.015 <= a <= 0.45)
    if readable < 4:
        continue
    # Prefer a crowd of visible people over one giant face plus specks.
    score = readable * 3 + len(acts) * 2 + min(n, 12)
    scored.append((score, n, len(acts), readable, round(sum(areas) / len(areas), 3), vid, ts))

scored.sort(reverse=True)
# Keep the best second per video, then print a diverse list.
best = {}
for row in scored:
    vid = row[5]
    if vid not in best:
        best[vid] = row
ranked = sorted(best.values(), reverse=True)
print("videos", len(ranked))
for row in ranked[:25]:
    print(row)
