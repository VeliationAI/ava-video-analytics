# Architecture

This project has two pipelines that share one data model. The census pipeline reads every public label and writes statistics. The preview pipeline reads one clip and draws those labels on frames so a person can see what the statistics mean.

```mermaid
flowchart LR
  zip["ava_v2.2.zip"] --> csv["Train and val CSVs"]
  csv --> census["analyze_ava.py"]
  census --> json["ava_analytics.json"]
  json --> paper["Research paper"]
  names["Video filename list"] --> pick["pick_clip.py"]
  csv --> pick
  pick --> one["One source clip"]
  csv --> render["render_preview.py"]
  one --> render
  render --> mp4["10 second labeled preview"]
```

## What one label is

AVA does not label a whole video with one action. A label is one action, on one person, at one second.

Each row of `ava_train_v2.2.csv` and `ava_val_v2.2.csv` has eight fields and no header:

| Field | Meaning |
| --- | --- |
| `video_id` | YouTube id of the source clip. |
| `middle_frame_timestamp` | Second in the source video. Stored as four digits, for example `1017`. |
| `x1, y1, x2, y2` | Person box. `0,0` is the top left of the frame. `1,1` is the bottom right. |
| `action_id` | Class id from `ava_action_list_v2.2.pbtxt`. Ids run from 1 to 80. |
| `person_id` | Integer that links the same person across neighboring seconds of that video. |

The same person at the same second is repeated once per action. A person who is sitting, listening, and watching produces three rows with the same video, timestamp, box, and person id, and three different action ids.

That is why the scripts group rows into a **person box** before they count “how many actions does one person have.”

## The three kinds of action

The class list tags every action with a `label_type`:

| Group | What it describes | Examples |
| --- | --- | --- |
| `PERSON_MOVEMENT` | How the body is posed or moving | stand, sit, walk, run |
| `PERSON_INTERACTION` | What the person does with another person | talk, listen, watch, hug |
| `OBJECT_MANIPULATION` | What the person does with an object | carry, eat, drink, read |

The original annotation protocol aims for one pose, up to three object interactions, and up to three person interactions on each box [Gu et al., CVPR 2018]. The census shows what that protocol produced: a typical box is one movement label plus one or two interaction labels. Object labels are less common, which is the long tail in the paper.

## Where the labels exist in time

Raters labeled seconds **902 through 1798** inclusive. That is 897 seconds, the 15 minutes from 15:02 to 29:58 of the source video. `ava_included_timestamps_v2.2.txt` lists those seconds.

A few seconds were excluded because raters marked the clip inappropriate. Those rows live in `ava_*_excluded_timestamps_v2.2.csv`. Training excludes 161 seconds across the whole split, so almost every second in the window was eligible.

The test split lists 131 video ids in `ava_test_v2.2.txt` and does not include action labels in the public zip.

## Census pipeline

`ava/analyze_ava.py` streams both CSVs once.

For every row it updates:

- a count per action id and per action group
- the set of videos, the set of `(video, second)` frames, and the set of `(video, second, person)` boxes
- a bit mask of the actions on that box, so multi-label stats do not need to store the action names
- the box area `width * height` in normalized coordinates
- the set of seconds each `(video, person)` track appears

After the scan it writes `ava/ava_analytics.json` with:

- split sizes
- the 80 classes sorted by training count, with the validation count beside each one
- the conditional co-occurrence of the eight most common classes
- training labels in 30-second buckets across the annotated window
- a histogram of box area

Co-occurrence is conditional. The cell “sit, given stand” is the fraction of stand boxes that also carry sit. The diagonal is 1 because a class always co-occurs with itself.

## Preview pipeline

`ava/pick_clip.py` scans the training CSV for an `.mp4` whose 12-second window has two to four people and the everyday classes sit, stand, walk, carry, listen, talk, and watch. It skips clips whose violent classes are a large share of the labels.

`ava/render_preview.py` then:

1. Loads the rows for `zlVkeKC6Ha8` between the chosen seconds.
2. Collapses those rows into one box and one action set per person per second.
3. Seeks the source file to each output frame. The preview is 8 frames per second for 10 seconds, starting at 1,017 s.
4. Interpolates the box between neighboring keyframes when those keyframes are at most 2.5 seconds apart. The action text switches at the halfway point between keyframes, because the text itself is only known once per second.
5. Draws the box and up to four action names, pose first.
6. Pipes raw frames to the ffmpeg binary shipped with `imageio-ffmpeg` and writes an H.264 MP4.

The source clip is about 47 minutes at 640×480 and 30 fps. The annotated timestamp is a real offset into that file, not an offset into a pre-cut 15-minute file.

## What is deliberately outside this system

- No detector, no training loop, and no mean average precision. The paper reports the label distribution, not model accuracy.
- The full video mirror is about 212 GB across 430 files. Only one clip is downloaded, and only to a temp directory.
- The 10-second labeled preview and four stills are in `ava/preview/`. The full source movie stays out of git because it is larger than GitHub's 100 MB file limit.

## How to read a result back to a row

Take the left person in the preview at t = 1,017 s. The training CSV has several rows whose video id is `zlVkeKC6Ha8`, timestamp is `1017`, and person id is the left-hand track. Their action ids include sit (11), touch (59), listen (74), and talk (79). The preview joins the short names from the class list and draws them on the box from that same row. The census counts each of those rows once when it builds the class histogram, and counts the group of rows once when it says “this person box has four labels.”
