# AVA video analytics

A readable census of the public [AVA Actions v2.2](https://research.google.com/ava/) labels, plus a short overlay that shows what one labeled second looks like on a real frame.

This repository does not train an action detector. It counts the labels Google already published, and it explains how those labels sit on a video.

## Read these first

- [Research paper](docs/research-paper.md) — what the labels say, with the measured numbers.
- [Architecture](docs/architecture.md) — how a CSV row becomes a box on a frame, and how the scripts fit together.

## What is in the repo

| Path | Role |
| --- | --- |
| `ava/analyze_ava.py` | Reads the train and validation CSVs and writes `ava/ava_analytics.json`. |
| `ava/ava_analytics.json` | The census: class counts, co-occurrence, box sizes, time profile. |
| `ava/pick_clip.py` | Finds a short clip with two to four people and everyday actions. |
| `ava/render_preview.py` | Draws person boxes and action names onto a 10-second preview. |
| `docs/research-paper.md` | The write-up of the census. |
| `docs/architecture.md` | Data model and pipeline. |

The movie file and the rendered preview are not in git. The raw annotation CSVs are not either. Both are downloaded from the public AVA mirror.

## Reproduce the census

```powershell
New-Item -ItemType Directory -Force -Path ava\annotations | Out-Null
curl.exe -L -o ava\ava_v2.2.zip https://s3.amazonaws.com/ava-dataset/annotations/ava_v2.2.zip
Expand-Archive -Force ava\ava_v2.2.zip ava\annotations
python ava\analyze_ava.py
```

`analyze_ava.py` uses only the Python standard library. The overlay needs the packages in `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
python ava\render_preview.py
```

`render_preview.py` expects the source clip at `%LOCALAPPDATA%\Temp\ava-preview\zlVkeKC6Ha8.mp4`.

## Headline measurements

From the public train and validation tables:

- 1,105,692 action labels on 299 videos.
- 87% of person boxes carry two or more actions. The average is 2.6.
- Five classes account for 75.6% of training labels: watch a person, stand, talk, listen, and sit.
- Stand, sit, and walk almost never share a box. Talk and listen rarely share one either.
- Labels are spread evenly across the 15-minute annotated window.

The full tables and the reasoning are in the paper.
