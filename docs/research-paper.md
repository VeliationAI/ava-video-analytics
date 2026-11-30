# How Atomic Actions Are Distributed in AVA v2.2

**A census of the public training and validation labels**

Veliation AI  
29 November 2026

## Abstract

AVA Actions v2.2 labels 80 atomic visual actions on people in movie clips, with a box and a person id at every annotated second. We measured the public training and validation tables directly: 1,105,692 action labels, 299 videos, and 426,346 person boxes. Five classes — watch a person, stand, talk, listen, and sit — account for 75.6% of training labels. 87% of person boxes carry at least two actions, and the average box carries 2.6. Pose classes behave like mutually exclusive states: stand and sit share a box about 1–2% of the time, and stand and walk almost never do. Talk and listen also rarely share a box, so they record the two sides of a conversation. Object manipulation is 15.1% of training labels and contains most of the rare classes. The annotated 15-minute window is temporally flat. These facts describe the label distribution a detector would have to fit. They are not a detection score.

## 1. Introduction

An atomic visual action is a short, visually checkable thing a person is doing: sitting, walking, talking, holding an object. A clip-level label such as “having dinner” hides those pieces. AVA was built so that each piece can be localized to a person and to a second [1].

The public release is large enough that the shape of the data is easy to miss if you only read the paper’s summary counts. This note answers four practical questions from the v2.2 tables themselves:

1. Which actions dominate the labels?
2. How many actions sit on one person at one second?
3. Which common actions occur together, and which ones exclude each other?
4. Are the labels piled up at the start or the end of the 15-minute window?

We also render one 10-second stretch with the boxes and names drawn on the frames, so the counts can be checked against a picture.

## 2. Background

Gu et al. introduced AVA as a dataset of spatio-temporally localized atomic actions in 15-minute movie segments [1]. Version 2.2 is the public release used by the ActivityNet challenges in 2018 and 2019. It has 235 training videos, 64 validation videos, and 131 test videos. The test action labels are not in the public annotation zip.

Each class belongs to one of three groups: person movement, person interaction, or object manipulation. The ActivityNet 2019 challenge scored 60 of the 80 classes and left out the sparsest object and interaction labels [2]. A later release, AVA-Kinetics, adds localized AVA labels on Kinetics clips [3]. This census covers AVA Actions v2.2 only.

The annotation files used here are `ava_v2.2.zip` from the CVDF mirror [4], downloaded from the official project page [2].

## 3. Data and method

### 3.1 Unit of analysis

A raw CSV row is one action on one person at one second. The units we report are:

- **Action label.** One CSV row.
- **Person box.** All rows that share a video id, a timestamp, and a person id. This is one person at one second, possibly with several actions.
- **Keyframe.** All person boxes that share a video id and a timestamp.
- **Track.** All seconds that share a video id and a person id. Track length is the number of distinct annotated seconds, which is a duration in seconds because the labels are spaced one second apart.

Box area is `(x2 - x1) * (y2 - y1)` in normalized frame coordinates. An area of 0.24 means the box covers 24% of the frame.

### 3.2 What was counted

`analyze_ava.py` streams `ava_train_v2.2.csv` and `ava_val_v2.2.csv` once. Class names and groups come from `ava_action_list_v2.2.pbtxt`. Membership in the 60-class challenge subset comes from `ava_action_list_v2.2_for_activitynet_2019.pbtxt`.

Co-occurrence is computed on training person boxes, for the eight most common classes. Each cell is the fraction of boxes that have the row class and also have the column class.

The time profile bins training labels into 60-second blocks starting at timestamp 902.

No model is trained. No frame is required for the census. One source clip is used only for the qualitative figure described in Section 5.

## 4. Results

### 4.1 Size of the labeled set

| | Train | Validation | Combined |
| --- | ---: | ---: | ---: |
| Videos | 235 | 64 | 299 |
| Action labels | 862,663 | 243,029 | 1,105,692 |
| Keyframes with a person | 184,378 | 50,252 | 234,630 |
| Person boxes | 332,353 | 93,993 | 426,346 |
| Person tracks | 87,026 | 25,283 | 112,309 |

The test list contains 131 video ids and no public action labels.

Each video has 897 candidate seconds (902 through 1798). Training excludes 161 of those seconds in total, validation excludes 37, and the test list excludes 66. Of the 210,634 included training seconds, 184,378 contain at least one person. That is 87.5%. Validation is 87.6% by the same calculation. A training video carries 3,671 labels on average (median 3,432, minimum 897, maximum 8,613).

### 4.2 Five classes are most of the data

Training label shares for the head of the distribution:

| Action | Group | Train labels | Train share | Val labels | Val share |
| --- | --- | ---: | ---: | ---: | ---: |
| watch (a person) | interaction | 168,148 | 19.5% | 46,276 | 19.0% |
| stand | movement | 166,357 | 19.3% | 43,722 | 18.0% |
| talk to (a person) | interaction | 110,267 | 12.8% | 29,753 | 12.2% |
| listen to (a person) | interaction | 106,816 | 12.4% | 29,805 | 12.3% |
| sit | movement | 100,323 | 11.6% | 29,507 | 12.1% |
| carry/hold (an object) | object | 80,451 | 9.3% | 23,075 | 9.5% |
| walk | movement | 40,771 | 4.7% | 12,270 | 5.0% |
| touch (an object) | object | 17,133 | 2.0% | 5,404 | 2.2% |

The first five classes are 75.6% of all training labels. Validation shares stay within about one percentage point of the training shares, so the 64-video validation split is a sample of the same mix, not a shift toward different actions.

By group, training labels are 46.2% person interaction (398,159), 38.7% person movement (334,126), and 15.1% object manipulation (130,378). Validation is 45.1%, 38.8%, and 16.1%.

### 4.3 A person box is a small stack of actions

On the training split, 87.0% of person boxes have two or more actions. The mean is 2.60 labels per box. The mode is 3 labels, which covers 126,882 boxes (38.2%). The counts are:

| Labels on the box | Training boxes |
| ---: | ---: |
| 1 | 43,092 |
| 2 | 109,054 |
| 3 | 126,882 |
| 4 | 46,276 |
| 5 | 6,598 |
| 6 | 434 |
| 7 | 17 |

Validation matches this shape: 87.0% multi-label, mean 2.59.

Among training keyframes that contain someone, 96,262 have one person (52.2%) and 57,258 have two (31.1%). The mean is 1.80 people per occupied keyframe. One keyframe has more than 12 annotated people.

### 4.4 Pose classes exclude each other

The table below is the percentage of training boxes with the row action that also have the column action. Only the eight most common classes are shown.

| Given | Watch | Stand | Talk | Listen | Sit | Carry | Walk | Touch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Watch | 100 | 60 | 36 | 44 | 28 | 22 | 7 | 5 |
| Stand | 61 | 100 | 36 | 37 | 1 | 24 | 0 | 4 |
| Talk | 55 | 55 | 100 | 10 | 33 | 23 | 8 | 5 |
| Listen | 70 | 57 | 10 | 100 | 33 | 23 | 7 | 6 |
| Sit | 47 | 2 | 36 | 35 | 100 | 19 | 0 | 9 |
| Carry | 47 | 49 | 32 | 30 | 24 | 100 | 19 | 4 |
| Walk | 29 | 1 | 22 | 17 | 0 | 37 | 100 | 1 |
| Touch | 53 | 34 | 34 | 39 | 54 | 18 | 3 | 100 |

Three patterns are stable enough to treat as structure, not noise:

- **One pose.** Stand given sit is 2%. Sit given stand is 1%. Walk given stand or sit rounds to 0%. A person box records one body state.
- **Social labels sit on top of the pose.** Watch is present on 61% of stand boxes and 47% of sit boxes. Talk is present on 36% of stand boxes and 36% of sit boxes. Among boxes already labeled talk, 55% are also standing and 33% are sitting.
- **Talk and listen are two roles.** Talk given listen is 10%, and listen given talk is 10%. They rarely describe the same person at the same second. Carry is the object class that actually travels with walking: 37% of walk boxes also carry or hold something.

### 4.5 The long tail

Forty of the 80 classes have fewer than 500 training labels. Sixteen have fewer than 100. The rarest class is extract, with 7 training labels and 6 validation labels.

The ActivityNet 2019 evaluation list keeps 60 classes and drops the sparsest remainder, including brush teeth, cook, chop, and fishing. The rarest class that is still on that list is point to (an object), with 97 training labels. A detector scored on raw accuracy can look strong while mostly predicting the five head classes.

### 4.6 Time and box size

Training labels by minute, counted from timestamp 902:

| Minute | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Labels (thousands) | 59.2 | 60.7 | 59.3 | 57.1 | 59.1 | 58.2 | 58.0 | 59.8 | 57.4 | 57.3 | 53.6 | 56.1 | 57.4 | 55.8 | 53.8 |

The window stays between 53.6k and 60.7k labels per minute. There is no pileup at the first or last minute.

Person tracks are short. On the training split the median track is 2 seconds, the mean is 3.82 seconds, the 90th percentile is 8 seconds, and the longest is 232 seconds. Validation is almost the same (median 2, mean 3.72, 90th percentile 8, maximum 136). The person id links a box to nearby seconds. It does not usually follow a person through the whole clip.

The median training box covers 24.0% of the frame. The 10th percentile is 3.8% and the 90th is 66.0%. The area histogram on 332,353 training boxes peaks in the 20–35% bin (69,049 boxes). 15,029 boxes, 4.5%, cover less than 2% of the frame.

## 5. What one labeled second looks like

To connect the census to a picture, we drew the labels for training video `zlVkeKC6Ha8` from t = 1,017 s through t = 1,027 s. The source file is a 640×480, 30 fps clip of about 47 minutes. The preview plays at 8 frames per second. Boxes are interpolated between the one-hertz keyframes. The text changes on the keyframe.

At t = 1,017 s two people are seated at a table:

- The person on the left is labeled sit, touch, listen, and talk.
- The person on the right is labeled sit, eat, listen, and watch.

That single frame is the common case from Section 4: one pose, plus social actions, plus an occasional object action, with talk and listen assigned to people who are facing each other. By t = 1,023 s the left person is labeled sit, touch, and talk, and the right person is labeled sit, eat, touch, and listen. The pose stays. The social and object labels move.

This is one clip chosen because the boxes are large enough to read. It is an illustration, not a sample from which we estimate the census. The census uses every public train and validation row.

## 6. What this means if you train on AVA

A model that predicts the five head classes on every person will already agree with most of the label rows. Class-balanced sampling, or the 60-class challenge subset, is what makes the tail visible. Evaluation that reports one number over all labels will be dominated by watch, stand, talk, listen, and sit.

The multi-label structure also says the output should be a set of actions per box, not one class. The pose slot is nearly one-of, and the interaction slot is where several labels stack. Treating all 80 classes as a flat softmax throws away that structure.

Short tracks mean the person id is a weak source of long-term identity. A model that needs a person followed for a minute will not get that from the track ids alone.

The flat time profile means a random second inside the annotated window is a fair training second. There is no reason, from the label counts, to prefer the start of the 15 minutes.

## 7. Limitations

The test labels are not public, so this census cannot describe the test distribution.

Track length counts annotated seconds, not a continuous identity check. Two different people can share a person id if the original linking did, and one person can break into several ids.

Co-occurrence is reported for the eight head classes only. Rare classes co-occur too rarely for a percentage table to be stable.

The preview uses one clip and linearly interpolates boxes between seconds. A cut inside a second can leave a box on a person who has left the shot until the next keyframe.

We did not download the 212 GB video mirror, and we did not train or evaluate a detector. Nothing in this paper is a mean average precision.

## 8. Conclusion

AVA v2.2 is a dense, multi-label, person-centered annotation of movie clips, and it is also a heavily skewed one. Most labels are a pose plus a social action. Stand, sit, and walk exclude each other. Talk and listen exclude each other. Object classes, and anything past the top five, are sparse. The 15-minute window is evenly filled, and the validation split follows the training mix. Those are the constraints the dataset actually imposes.

## References

[1] C. Gu, C. Sun, D. A. Ross, C. Vondrick, C. Pantofaru, Y. Li, S. Vijayanarasimhan, G. Toderici, S. Ricco, R. Sukthankar, C. Schmid, and J. Malik. “AVA: A Video Dataset of Spatio-temporally Localized Atomic Visual Actions.” *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 2018. https://arxiv.org/abs/1705.08421

[2] Google Research. “AVA: A Video Dataset of Atomic Visual Action.” https://research.google.com/ava/ and the v2.2 download notes at https://research.google.com/ava/download.html

[3] A. Li, M. Thotakuri, D. A. Ross, J. Carreira, A. Vostrikov, and A. Zisserman. “The AVA-Kinetics Localized Human Actions Video Dataset.” arXiv:2005.00214, 2020. https://arxiv.org/abs/2005.00214

[4] CVDF. AVA dataset mirror and file-name lists. https://github.com/cvdfoundation/ava-dataset and https://s3.amazonaws.com/ava-dataset/annotations/ava_v2.2.zip

The numeric tables in this paper are computed by `ava/analyze_ava.py` and stored in `ava/ava_analytics.json`. Re-running that script on the same v2.2 zip reproduces them.
