"""Summarize AVA v2.2 action annotations for video analytics."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "annotations"
OUT = Path(__file__).resolve().parent / "ava_analytics.json"


def load_actions(path: Path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"label\s*\{(.*?)\}", text, flags=re.S)
    actions = {}
    for block in blocks:
        name = re.search(r'name:\s*"([^"]+)"', block).group(1)
        label_id = int(re.search(r"label_id:\s*(\d+)", block).group(1))
        label_type = re.search(r"label_type:\s*(\w+)", block).group(1)
        actions[label_id] = {"name": name, "type": label_type}
    return actions


def load_challenge_ids(path: Path):
    ids = []
    for match in re.finditer(r"id:\s*(\d+)", path.read_text(encoding="utf-8")):
        ids.append(int(match.group(1)))
    return set(ids)


def count_lines(path: Path) -> int:
    with path.open(encoding="utf-8") as handle:
        return sum(1 for line in handle if line.strip())


def analyze_split(path: Path):
    action_counts = Counter()
    type_counts = Counter()
    videos = set()
    frames = set()
    # (video, ts, person) -> action bitmask, box area (first seen)
    instances = {}
    # (video, person) -> timestamp count via set
    tracks = defaultdict(set)
    # timestamp -> annotation rows
    ts_rows = Counter()
    areas = []
    box_w = []
    box_h = []

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        for row in reader:
            if not row or len(row) < 8:
                continue
            video, ts_s, x1, y1, x2, y2, action_s, person_s = row[:8]
            ts = int(ts_s)
            action = int(action_s)
            person = int(person_s)
            x1f, y1f, x2f, y2f = float(x1), float(y1), float(x2), float(y2)
            w = max(0.0, x2f - x1f)
            h = max(0.0, y2f - y1f)
            area = w * h

            videos.add(video)
            frames.add((video, ts))
            action_counts[action] += 1
            ts_rows[ts] += 1
            key = (video, ts, person)
            prev = instances.get(key)
            if prev is None:
                instances[key] = [1 << (action - 1), area, w, h]
                areas.append(area)
                box_w.append(w)
                box_h.append(h)
            else:
                prev[0] |= 1 << (action - 1)
            tracks[(video, person)].add(ts)

    return {
        "rows": sum(action_counts.values()),
        "videos": videos,
        "frames": len(frames),
        "instances": instances,
        "action_counts": action_counts,
        "ts_rows": ts_rows,
        "areas": areas,
        "box_w": box_w,
        "box_h": box_h,
        "tracks": tracks,
    }


def percentile(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, int(round((p / 100) * (len(sorted_vals) - 1)))))
    return sorted_vals[idx]


def hist_counts(values, edges):
    counts = [0] * (len(edges) - 1)
    for value in values:
        for i in range(len(edges) - 1):
            if edges[i] <= value < edges[i + 1] or (i == len(edges) - 2 and value == edges[-1]):
                counts[i] += 1
                break
    return counts


def main():
    actions = load_actions(ROOT / "ava_action_list_v2.2.pbtxt")
    challenge = load_challenge_ids(ROOT / "ava_action_list_v2.2_for_activitynet_2019.pbtxt")
    train = analyze_split(ROOT / "ava_train_v2.2.csv")
    val = analyze_split(ROOT / "ava_val_v2.2.csv")

    def split_summary(split, name):
        labels_per_instance = Counter()
        persons_per_frame = Counter()
        frame_people = Counter()
        for (video, ts, _person), (mask, _area, _w, _h) in split["instances"].items():
            nlab = mask.bit_count()
            labels_per_instance[nlab] += 1
            frame_people[(video, ts)] += 1
        persons_per_frame = Counter(frame_people.values())
        track_lengths = [len(ts) for ts in split["tracks"].values()]
        track_lengths.sort()
        areas = sorted(split["areas"])
        return {
            "split": name,
            "annotation_rows": split["rows"],
            "videos": len(split["videos"]),
            "annotated_frames": split["frames"],
            "person_instances": len(split["instances"]),
            "person_tracks": len(split["tracks"]),
            "labels_per_instance": {str(k): labels_per_instance[k] for k in sorted(labels_per_instance)},
            "multi_label_share": round(
                sum(v for k, v in labels_per_instance.items() if k >= 2) / max(1, len(split["instances"])),
                4,
            ),
            "mean_labels_per_instance": round(
                sum(k * v for k, v in labels_per_instance.items()) / max(1, len(split["instances"])),
                3,
            ),
            "persons_per_frame": {str(k): persons_per_frame[k] for k in sorted(persons_per_frame) if k <= 12},
            "persons_per_frame_gt12": sum(v for k, v in persons_per_frame.items() if k > 12),
            "mean_persons_per_frame": round(
                sum(k * v for k, v in persons_per_frame.items()) / max(1, split["frames"]),
                3,
            ),
            "track_len_p50": percentile(track_lengths, 50),
            "track_len_p90": percentile(track_lengths, 90),
            "track_len_max": track_lengths[-1] if track_lengths else 0,
            "mean_track_seconds": round(sum(track_lengths) / max(1, len(track_lengths)), 2),
            "box_area_p50": round(percentile(areas, 50), 4),
            "box_area_p10": round(percentile(areas, 10), 4),
            "box_area_p90": round(percentile(areas, 90), 4),
        }

    train_s = split_summary(train, "train")
    val_s = split_summary(val, "val")

    # Action tables
    def action_table(counter):
        rows = []
        total = sum(counter.values()) or 1
        for aid, meta in sorted(actions.items()):
            n = counter.get(aid, 0)
            rows.append(
                {
                    "id": aid,
                    "name": meta["name"],
                    "type": meta["type"],
                    "count": n,
                    "share": round(n / total, 5),
                    "in_activitynet60": aid in challenge,
                }
            )
        rows.sort(key=lambda r: r["count"], reverse=True)
        return rows

    train_actions = action_table(train["action_counts"])
    val_actions = {r["id"]: r["count"] for r in action_table(val["action_counts"])}
    for row in train_actions:
        row["val_count"] = val_actions.get(row["id"], 0)

    type_train = Counter()
    type_val = Counter()
    for aid, n in train["action_counts"].items():
        type_train[actions[aid]["type"]] += n
    for aid, n in val["action_counts"].items():
        type_val[actions[aid]["type"]] += n

    # Co-occurrence on train person-instances for the 8 most common actions
    top_ids = [r["id"] for r in train_actions[:8]]
    co = {a: Counter() for a in top_ids}
    support = Counter()
    for mask, _area, _w, _h in train["instances"].values():
        present = [aid for aid in top_ids if mask & (1 << (aid - 1))]
        for aid in present:
            support[aid] += 1
            for other in present:
                co[aid][other] += 1
    co_matrix = []
    for aid in top_ids:
        co_matrix.append(
            {
                "id": aid,
                "name": actions[aid]["name"],
                "with": [
                    round(co[aid][other] / support[aid], 3) if support[aid] else 0
                    for other in top_ids
                ],
            }
        )

    # Temporal profile: annotations per second, binned to 30-second buckets from 902
    bucket = Counter()
    for ts, n in train["ts_rows"].items():
        # timestamps are absolute seconds in the source video, annotated ~902-1798
        offset = ts - 902
        b = max(0, offset // 30)
        bucket[b] += n
    max_bucket = max(bucket) if bucket else 0
    temporal = [{"bucket_start_sec": 902 + i * 30, "annotations": bucket.get(i, 0)} for i in range(max_bucket + 1)]

    # Box area histogram on train person boxes
    area_edges = [0, 0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.01]
    area_labels = ["0-2%", "2-5%", "5-10%", "10-20%", "20-35%", "35-50%", "50-75%", "75-100%"]
    area_hist = hist_counts(train["areas"], area_edges)

    # Labels per video
    rows_per_video = Counter()
    with (ROOT / "ava_train_v2.2.csv").open(encoding="utf-8") as handle:
        for line in handle:
            vid = line.split(",", 1)[0]
            rows_per_video[vid] += 1
    video_counts = sorted(rows_per_video.values())

    excluded = {
        "train": count_lines(ROOT / "ava_train_excluded_timestamps_v2.2.csv"),
        "val": count_lines(ROOT / "ava_val_excluded_timestamps_v2.2.csv"),
        "test": count_lines(ROOT / "ava_test_excluded_timestamps_v2.2.csv"),
    }
    test_videos = count_lines(ROOT / "ava_test_v2.2.txt")
    included_ts = count_lines(ROOT / "ava_included_timestamps_v2.2.txt")

    # Rare classes: fewer than 500 train labels
    rare = [r for r in train_actions if r["count"] < 500]
    head5 = sum(r["count"] for r in train_actions[:5])
    train_total = train_s["annotation_rows"]

    payload = {
        "dataset": "AVA Actions v2.2",
        "source": "https://research.google.com/ava/",
        "annotation_zip": "https://s3.amazonaws.com/ava-dataset/annotations/ava_v2.2.zip",
        "classes": 80,
        "challenge_classes": len(challenge),
        "splits": {"train": train_s, "val": val_s},
        "test_videos_unlabeled": test_videos,
        "included_timestamp_count": included_ts,
        "excluded_timestamps": excluded,
        "type_counts": {
            "train": dict(type_train),
            "val": dict(type_val),
        },
        "actions_by_train_count": train_actions,
        "cooccurrence_top8": {
            "ids": top_ids,
            "names": [actions[i]["name"] for i in top_ids],
            "matrix_conditional": co_matrix,
        },
        "temporal_30s_train": temporal,
        "box_area_hist_train": {"labels": area_labels, "counts": area_hist},
        "train_labels_per_video": {
            "min": video_counts[0],
            "p50": percentile(video_counts, 50),
            "p90": percentile(video_counts, 90),
            "max": video_counts[-1],
            "mean": round(sum(video_counts) / len(video_counts), 1),
        },
        "head5_share_train": round(head5 / train_total, 4),
        "rare_under_500_train": [
            {"name": r["name"], "count": r["count"], "type": r["type"]} for r in rare
        ],
        "combined": {
            "annotation_rows": train_s["annotation_rows"] + val_s["annotation_rows"],
            "videos": train_s["videos"] + val_s["videos"],
            "person_instances": train_s["person_instances"] + val_s["person_instances"],
            "annotated_frames": train_s["annotated_frames"] + val_s["annotated_frames"],
        },
    }
    OUT.write_text(json.dumps(payload), encoding="utf-8")
    print(f"wrote {OUT}")
    print("combined rows", payload["combined"]["annotation_rows"])
    print("videos", payload["combined"]["videos"], "test", test_videos)
    print("head5", payload["head5_share_train"])
    print("top5", [(r["name"], r["count"]) for r in train_actions[:5]])
    print("rare", len(rare))


if __name__ == "__main__":
    main()
