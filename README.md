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
| `dashboard/index.html` | Analysis desk: speed, smoothness, resolution, and zoom. |

The 10-second labeled preview and its stills are in `ava/preview/`. The full source movie is not: it is about 219 MB, and GitHub rejects files over 100 MB. The raw train and validation CSVs are downloaded from the public mirror rather than stored here.

## Analysis desk

Open the labeled clips in a player you can operate. Slow and fast change playback speed. Smoothness blends the previous frame into the current one. Resolution redraws the same picture at 480p, 720p, 1080p, or the file’s own size. Zoom and drag inspect a person box.

```powershell
python -m http.server 8765
```

Then open [http://127.0.0.1:8765/dashboard/](http://127.0.0.1:8765/dashboard/).

The hosted desk is [https://ava-analysis-desk.onrender.com/](https://ava-analysis-desk.onrender.com/).

## Sound and the listening brain

`sound-brain/` is a separate page. It plays synthesized syllables and five Sanskrit shlokas on a top view of the two hemispheres. It is not part of the AVA census, and it is not a medical claim.

The hosted page is [https://sound-listening-brain.onrender.com/](https://sound-listening-brain.onrender.com/).

## Examples

The first previews were 480p because that is the resolution of the AVA file mirror. These three are the same labels drawn on the higher-resolution YouTube copies.

[Play all three](ava/preview/hq-examples.mp4) · [1080p dance](ava/preview/hq-dance.mp4) · [720p crowd](ava/preview/hq-crowd.mp4) · [720p group](ava/preview/hq-group.mp4)

![1080p dance scene, 14 people, 43 labels](ava/preview/hq-dance.jpg)

![720p crowd, 9 people, 29 labels](ava/preview/hq-crowd.jpg)

![720p market group, 11 people, 28 labels](ava/preview/hq-group.jpg)

[Play the earlier 480p cut](ava/preview/overwhelming.mp4). Four crowded seconds from the low-resolution mirror, back to back. Every box is one person. The header is the count for that frame. The line along the bottom is the set of actions in the shot.

A dinner where ten people are singing, clapping, and playing. One frame carries 38 action labels.

![Party scene with ten labeled people](ava/preview/party.jpg)

A card table. Eleven people, including play board game, bend/bow, and put down.

![Crowded card table with eleven labeled people](ava/preview/board-game.jpg)

A desert crowd: lie/sleep, crouch/kneel, ride, watch. Eleven people, 25 labels.

![Desert crowd with eleven labeled people](ava/preview/ride.jpg)

Eight people in one grab. Stand, bend/bow, listen, and grab land on the same second.

![Group of eight labeled people](ava/preview/group.jpg)

The quieter two-person dinner, for comparison, is still here: [ava_how_it_works.mp4](ava/preview/ava_how_it_works.mp4). Individual scenes are also saved as [party.mp4](ava/preview/party.mp4), [board-game.mp4](ava/preview/board-game.mp4), [ride.mp4](ava/preview/ride.mp4), and [group.mp4](ava/preview/group.mp4).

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
