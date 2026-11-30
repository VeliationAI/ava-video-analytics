"""Pick a short, conversation-heavy AVA clip for a visual demo."""

import csv
from collections import defaultdict
from pathlib import Path

ann = Path(__file__).resolve().parent / "annotations" / "ava_train_v2.2.csv"
names = Path(__file__).resolve().parent / "ava_file_names_trainval_v2.1.txt"
ext = {}
for line in names.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line:
        continue
    stem, _, suffix = line.rpartition(".")
    ext[stem] = suffix

# action ids we want to show: stand, sit, talk, listen, watch, walk, carry
KEEP = {11, 12, 14, 17, 74, 79, 80}
# skip clips dominated by violence
SKIP = {9, 52, 64, 71}

by_video = defaultdict(lambda: defaultdict(set))
counts = defaultdict(lambda: defaultdict(int))
with ann.open(encoding="utf-8") as handle:
    for row in csv.reader(handle):
        vid, ts, _x1, _y1, _x2, _y2, action, person = row[:8]
        ts_i = int(ts)
        act = int(action)
        by_video[vid][ts_i].add((int(person), act))
        counts[vid][act] += 1

candidates = []
for vid, frames in by_video.items():
    if ext.get(vid) not in {"mp4", "webm"}:
        continue
    violent = sum(counts[vid][a] for a in SKIP)
    social = sum(counts[vid][a] for a in KEEP)
    if violent > social * 0.15:
        continue
    # find a 12-second window with several people and social labels
    timestamps = sorted(frames)
    best = None
    for i, start in enumerate(timestamps):
        if start + 12 > timestamps[-1]:
            break
        window = [t for t in timestamps if start <= t < start + 12]
        if len(window) < 8:
            continue
        people = set()
        acts = set()
        for t in window:
            for person, act in frames[t]:
                people.add(person)
                acts.add(act)
        if not 2 <= len(people) <= 4:
            continue
        score = len(acts & KEEP) * 5 + len(window) - abs(len(people) - 3)
        if best is None or score > best[0]:
            best = (score, start, len(people), sorted(acts & KEEP), len(window))
    if best:
        candidates.append((best[0], vid, ext[vid], best[1], best[2], best[3], best[4], social, violent))

candidates.sort(reverse=True)
for row in candidates[:12]:
    print(row)
