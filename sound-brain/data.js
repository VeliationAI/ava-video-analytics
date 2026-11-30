/* Open evidence for the sound-to-brain desk.
   The OM peaks are transcribed from Kalyani et al., Int J Yoga 2011, Table 1
   (PMC3099099). They are Talairach coordinates of deactivation, OM versus rest.
   This file does not contain a new MRI analysis. */
const SOURCES = {
  kalyani2011: {
    id: "kalyani2011",
    short: "Kalyani 2011",
    title: "Neurohemodynamic correlates of OM chanting: a pilot fMRI study",
    detail: "12 right-handed volunteers (9 men), SPM5, audible OM versus rest and versus ssss. Family-wise error p < 0.001. Coordinates are Talairach.",
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3099099/"
  },
  auditory: {
    id: "auditory",
    short: "Auditory pathway",
    title: "Any sound that reaches the ear drives the ascending auditory pathway",
    detail: "Cochlea, brainstem, medial geniculate of the thalamus, then Heschl's gyrus. This is textbook anatomy, not a cluster from the OM paper.",
    url: "https://neurosynth.org/analyses/terms/auditory/"
  },
  hickok: {
    id: "hickok",
    short: "Hickok and Poeppel 2007",
    title: "The cortical organization of speech processing",
    detail: "A ventral stream maps sound toward meaning along temporal cortex. A dorsal stream maps sound toward articulation, through parietal and frontal speech areas.",
    url: "https://doi.org/10.1038/nrn2113"
  },
  bouchard: {
    id: "bouchard",
    short: "Bouchard 2013",
    title: "Functional organization of human sensorimotor cortex for speech articulation",
    detail: "Direct cortical recordings separate lips, jaw, tongue, and larynx along ventral sensorimotor cortex. Place of articulation is a motor action, not a separate mystical center.",
    url: "https://doi.org/10.1038/nature11911"
  },
  narratives: {
    id: "narratives",
    short: "OpenNeuro ds002345",
    title: "Narratives: open fMRI while people listen to spoken stories",
    detail: "345 people, phoneme- and word-timed transcripts. Use this when you want real listening MRI, not a schematic.",
    url: "https://openneuro.org/datasets/ds002345"
  },
  lebel: {
    id: "lebel",
    short: "OpenNeuro ds003020",
    title: "Natural language fMRI with a phoneme feature space",
    detail: "Eight listeners, about 27 stories each, hand-checked phoneme and word timing, plus a public encoding-model library.",
    url: "https://openneuro.org/datasets/ds003020"
  },
  eeg: {
    id: "eeg",
    short: "OM EEG literature",
    title: "Theta is the band most often reported for OM",
    detail: "Short OM sessions are most consistently linked with theta (4–8 Hz), often with alpha (8–12 Hz). Speech sounds weigh more toward faster bands over the sides of the head. The colors are that summary, timed to the syllable. They are not a recording from one person.",
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC11325691/"
  }
};

const REGIONS = [
  { id: "auditory", name: "Primary auditory cortex", place: "Heschl's gyrus", surface: true, x: 63, y: 47 },
  { id: "stg", name: "Superior temporal cortex", place: "Voice and speech sounds", surface: true, x: 66, y: 60 },
  { id: "broca", name: "Inferior frontal gyrus", place: "Speech planning", surface: true, x: 30, y: 44 },
  { id: "premotor", name: "Ventral premotor cortex", place: "Lips, tongue, larynx actions", surface: true, x: 36, y: 31 },
  { id: "sma", name: "Supplementary motor area", place: "Starting a movement, rhythm", surface: true, x: 49, y: 15 },
  { id: "acc", name: "Anterior cingulate", place: "Medial frontal cortex", surface: false },
  { id: "ofc", name: "Orbitofrontal cortex", place: "Ventromedial frontal cortex", surface: false },
  { id: "amygdala", name: "Amygdala", place: "Medial temporal lobe", surface: false },
  { id: "hippocampus", name: "Hippocampus", place: "Medial temporal lobe", surface: false },
  { id: "parahippocampal", name: "Parahippocampal gyrus", place: "Medial temporal lobe", surface: false },
  { id: "insula", name: "Insula", place: "Buried in the lateral fissure", surface: false },
  { id: "thalamus", name: "Thalamus", place: "Deep, on the way to cortex", surface: false },
  { id: "striatum", name: "Ventral striatum", place: "Reward-related, deep", surface: false },
  { id: "cerebellum", name: "Cerebellum", place: "Timing", surface: true, x: 78, y: 78 }
];

const OM_PEAKS = [
  ["Right amygdala", "amygdala", 24, -10, -8, 5.2],
  ["Left anterior cingulate", "acc", -2, 45, -2, 10.2],
  ["Right anterior cingulate", "acc", 12, 49, -1, 9.8],
  ["Left hippocampus", "hippocampus", -32, -18, -11, 6.5],
  ["Right hippocampus", "hippocampus", 30, -31, -5, 4.6],
  ["Left insula", "insula", -28, 19, -6, 6.5],
  ["Right insula", "insula", 38, 15, -6, 4.9],
  ["Left orbitofrontal cortex", "ofc", -28, 29, -8, 6.6],
  ["Right orbitofrontal cortex", "ofc", 30, 29, -8, 7.3],
  ["Left parahippocampal gyrus", "parahippocampal", -30, -20, -21, 5.1],
  ["Right parahippocampal gyrus", "parahippocampal", 32, -28, -22, 5.0],
  ["Left thalamus", "thalamus", -14, -5, 13, 6.6],
  ["Right thalamus", "thalamus", 16, -7, 11, 6.2]
];

const HEAR = [
  { region: "auditory", direction: "path", source: "auditory", because: "The sound is audible, so it takes the ordinary route into auditory cortex." },
  { region: "thalamus", direction: "path", source: "auditory", because: "The medial geniculate is the thalamic relay for hearing. This is not the thalamic deactivation in the OM table." }
];

const SPEAK = [
  { region: "premotor", direction: "speak", source: "bouchard", because: "Saying a syllable is a mouth and larynx action." },
  { region: "broca", direction: "speak", source: "hickok", because: "Planning the syllable uses the dorsal speech stream." },
  { region: "stg", direction: "path", source: "hickok", because: "The speaker also hears their own voice." }
];

const OM_DOWN = [
  ["acc", "Largest peaks in the table. Both anterior cingulate gyri were quieter than rest."],
  ["ofc", "Both orbitofrontal cortices were quieter than rest."],
  ["amygdala", "Right amygdala only. The left amygdala was not a significant peak."],
  ["hippocampus", "Both hippocampi were quieter than rest."],
  ["parahippocampal", "Both parahippocampal gyri were quieter than rest."],
  ["insula", "Both insulae were quieter than rest."],
  ["thalamus", "Both thalami were quieter than rest. Hearing still uses thalamus; this peak is a decrease versus rest, not the relay turning on."]
].map(function (row) {
  return { region: row[0], direction: "down", source: "kalyani2011", because: row[1] };
});

const CHANT_LIMIT = "The colors follow the syllable that is sounding: speech toward the sides of both hemispheres, a hum toward the midline, a pause toward the slower bands. Reciting a shloka can be part of a calm routine. Nothing on this page shows that it cures a disease or turns a particular organ on. It sits beside medical care, food, movement, and sleep.";

const CHANT_EFFECTS = HEAR.concat(SPEAK).concat([
  { region: "sma", direction: "speak", source: "hickok", because: "Keeping a recited line in time is a motor timing action, in the same family as other rhythmic sound." },
  { region: "cerebellum", direction: "speak", source: "hickok", because: "Interval timing is associated with the cerebellum. A shloka does not get its own organ map on this page." }
]);

const TONE = {
  a: ["a", "vowel", 730, 1090],
  aa: ["a", "vowel", 710, 1100],
  i: ["i", "vowel", 270, 2290],
  u: ["u", "vowel", 300, 870],
  e: ["i", "vowel", 470, 1960],
  o: ["u", "vowel", 500, 840],
  m: ["m", "nasal", 250, 1080],
  n: ["m", "nasal", 320, 1350],
  r: ["a", "vowel", 420, 1400],
  y: ["i", "vowel", 340, 2100],
  v: ["u", "vowel", 400, 950],
  l: ["a", "vowel", 420, 1200],
  s: ["hiss", "fric", 730, 1090, 4600],
  sh: ["hiss", "fric", 730, 1090, 2600],
  h: ["hiss", "fric", 620, 1200, 800]
};

function N(key, script, label, dur, burst) {
  const row = TONE[key];
  return {
    kind: row[0],
    tone: burst ? "burst" : row[1],
    f1: row[2],
    f2: row[3],
    hp: burst || row[4] || 0,
    script: script,
    label: label,
    dur: dur,
    pitch: dur >= 0.48 ? 104 : 116
  };
}

function G(dur) {
  return { kind: "rest", tone: "rest", script: "·", label: "·", dur: dur || 0.3 };
}

function verse(linesOfNotes) {
  const steps = [];
  linesOfNotes.forEach((notes, index) => {
    notes.forEach((note) => {
      steps.push(Object.assign({ line: index }, note));
    });
    steps.push(Object.assign({ line: index }, G(0.34)));
  });
  return steps;
}

function block(steps, title, lineIndex) {
  const body = steps.map((step) => Object.assign({}, step, { label: title, line: lineIndex }));
  body.push(Object.assign(G(0.55), { label: title, line: lineIndex }));
  return body;
}

const DHANVANTARI_STEPS = verse([
  [N("o", "ॐ", "om", 0.42), N("m", "म्", "m", 0.46), N("n", "न", "na", 0.32, 1400), N("o", "मो", "mo", 0.4), N("a", "भ", "bha", 0.34, 700), N("a", "ग", "ga", 0.32, 1100), N("a", "व", "va", 0.32), N("e", "ते", "te", 0.4), N("aa", "वा", "vā", 0.48), N("u", "सु", "su", 0.34), N("e", "दे", "de", 0.36, 1800), N("aa", "वा", "vā", 0.42), N("a", "य", "ya", 0.36), N("a", "धन्", "dhan", 0.36, 2000), N("a", "वन्", "van", 0.34), N("a", "त", "ta", 0.3, 4200), N("a", "र", "ra", 0.3), N("e", "ये", "ye", 0.5)],
  [N("a", "अ", "a", 0.28), N("r", "मृ", "mṛ", 0.34), N("a", "त", "ta", 0.3, 4200), N("a", "क", "ka", 0.3, 1800), N("a", "ल", "la", 0.3), N("sh", "श", "śa", 0.34), N("a", "हस्", "has", 0.34), N("aa", "ता", "tā", 0.46, 4200), N("a", "य", "ya", 0.34), N("a", "सर्", "sar", 0.34, 4600), N("aa", "वा", "vā", 0.42), N("a", "म", "ma", 0.32), N("a", "य", "ya", 0.32), N("i", "वि", "vi", 0.3), N("aa", "ना", "nā", 0.42, 1400), N("sh", "शा", "śā", 0.4), N("aa", "ना", "nā", 0.42, 1400), N("a", "य", "ya", 0.46)],
  [N("e", "त्रै", "trai", 0.4, 4200), N("o", "लोक्", "lok", 0.38), N("a", "य", "ya", 0.3), N("aa", "ना", "nā", 0.42, 1400), N("aa", "था", "thā", 0.44, 3800), N("a", "य", "ya", 0.32), N("i", "श्री", "śrī", 0.46), N("a", "म", "ma", 0.28), N("aa", "हा", "hā", 0.42, 800), N("i", "विष्", "viṣ", 0.36), N("a", "ण", "ṇa", 0.32, 2800), N("e", "वे", "ve", 0.4), N("a", "न", "na", 0.3, 1400), N("a", "मः", "maḥ", 0.5)]
]);

const MRITYUNJAYA_STEPS = verse([
  [N("o", "ॐ", "om", 0.42), N("m", "म्", "m", 0.42), N("a", "त्र्यम्", "tryam", 0.48, 4200), N("a", "ब", "ba", 0.28, 500), N("a", "कं", "kam", 0.36, 1800), N("a", "य", "ya", 0.3), N("aa", "जा", "jā", 0.46, 2400), N("a", "म", "ma", 0.3), N("e", "हे", "he", 0.42, 800)],
  [N("u", "सु", "su", 0.32), N("a", "गन्", "gan", 0.34, 1100), N("i", "धिं", "dhim", 0.4, 2000), N("u", "पुष्", "puṣ", 0.38, 700), N("i", "टि", "ṭi", 0.3, 3500), N("a", "वर्", "var", 0.34), N("a", "ध", "dha", 0.3, 2000), N("a", "नम्", "nam", 0.48, 1400)],
  [N("u", "उर्", "ur", 0.34), N("aa", "वा", "vā", 0.4), N("u", "रु", "ru", 0.3), N("a", "कम्", "kam", 0.36, 1800), N("i", "इ", "i", 0.26), N("a", "व", "va", 0.3), N("a", "बन्", "ban", 0.34, 500), N("a", "ध", "dha", 0.28, 2000), N("aa", "नान्", "nān", 0.5, 1400)],
  [N("r", "मृ", "mṛ", 0.32), N("o", "त्योर्", "tyor", 0.46, 4200), N("u", "मुक्", "muk", 0.34), N("i", "षी", "ṣī", 0.46), N("a", "य", "ya", 0.3), N("aa", "मा", "mā", 0.46), N("r", "मृ", "mṛ", 0.32), N("aa", "तात्", "tāt", 0.55, 4200)]
]);

const GAYATRI_STEPS = verse([
  [N("o", "ॐ", "om", 0.4), N("m", "म्", "m", 0.4), N("u", "भूर्", "bhūr", 0.5, 700), N("u", "भु", "bhu", 0.32, 700), N("a", "वः", "vaḥ", 0.4), N("a", "स्वः", "svaḥ", 0.5)],
  [N("a", "तत्", "tat", 0.32, 4200), N("a", "स", "sa", 0.28), N("i", "वि", "vi", 0.28), N("u", "तुर्", "tur", 0.34, 4200), N("a", "व", "va", 0.28), N("e", "रे", "re", 0.32), N("a", "ण्यं", "ṇyam", 0.48, 2800), N("a", "भर्", "bhar", 0.34, 700), N("o", "गो", "go", 0.36, 1100), N("e", "दे", "de", 0.32, 1800), N("a", "व", "va", 0.28), N("a", "स्य", "sya", 0.36), N("i", "धी", "dhī", 0.5, 1800), N("a", "म", "ma", 0.28), N("i", "हि", "hi", 0.4, 800)],
  [N("i", "धि", "dhi", 0.3, 1800), N("o", "यो", "yo", 0.36), N("o", "यो", "yo", 0.36), N("a", "नः", "naḥ", 0.4, 1400), N("a", "प्र", "pra", 0.32, 800), N("o", "चो", "co", 0.36, 3200), N("a", "द", "da", 0.28, 2000), N("aa", "यात्", "yāt", 0.55)]
]);

const GAYATRI_VOICE = "https://upload.wikimedia.org/wikipedia/commons/transcoded/e/e4/Gayatri_Mantra_as_it_is_2021_02_13_05_48_%2B.wav/Gayatri_Mantra_as_it_is_2021_02_13_05_48_%2B.wav.mp3";

const GAYATRI_VOICE_STEPS = [
  { kind: "a", tone: "vowel", script: "ॐ", label: "om", dur: 5.9, line: 0, f1: 520, f2: 1200, pitch: 140 },
  { kind: "a", tone: "vowel", script: "तत्", label: "tat", dur: 5.85, line: 1, f1: 500, f2: 1400, pitch: 140 },
  { kind: "a", tone: "vowel", script: "भर्", label: "bhar", dur: 5.5, line: 2, f1: 480, f2: 1300, pitch: 138 },
  { kind: "i", tone: "vowel", script: "धि", label: "dhi", dur: 5.02, line: 3, f1: 360, f2: 1900, pitch: 136 }
];

const SARVE_STEPS = verse([
  [N("a", "सर्", "sar", 0.34, 4600), N("e", "वे", "ve", 0.36), N("a", "भ", "bha", 0.3, 700), N("a", "वन्", "van", 0.34), N("u", "तु", "tu", 0.32, 4200), N("u", "सु", "su", 0.3), N("i", "खि", "khi", 0.32, 2000), N("a", "नः", "naḥ", 0.48, 1400)],
  [N("a", "सर्", "sar", 0.34, 4600), N("e", "वे", "ve", 0.34), N("a", "सन्", "san", 0.34), N("u", "तु", "tu", 0.3, 4200), N("i", "नि", "ni", 0.28, 1400), N("aa", "रा", "rā", 0.42), N("a", "म", "ma", 0.28), N("aa", "याः", "yāḥ", 0.52)],
  [N("a", "सर्", "sar", 0.34, 4600), N("e", "वे", "ve", 0.32), N("a", "भ", "bha", 0.28, 700), N("aa", "द्रा", "drā", 0.42, 1800), N("i", "णि", "ṇi", 0.3, 2800), N("a", "पश्", "paś", 0.34, 800), N("a", "यन्", "yan", 0.34), N("u", "तु", "tu", 0.42, 4200)],
  [N("aa", "मा", "mā", 0.4), N("a", "कश्", "kaś", 0.36, 1800), N("i", "चिद्", "cid", 0.34, 3200), N("u", "दुः", "duḥ", 0.36, 1800), N("a", "ख", "kha", 0.28, 2000), N("aa", "भाग्", "bhāg", 0.44, 700), N("a", "भ", "bha", 0.28, 700), N("e", "वेत्", "vet", 0.52)]
]);

const ASATO_STEPS = verse([
  [N("a", "अ", "a", 0.26), N("a", "स", "sa", 0.28), N("o", "तो", "to", 0.36, 4200), N("aa", "मा", "mā", 0.46), N("a", "सद्", "sad", 0.34), N("a", "ग", "ga", 0.28, 1100), N("a", "म", "ma", 0.28), N("a", "य", "ya", 0.4)],
  [N("a", "त", "ta", 0.28, 4200), N("a", "म", "ma", 0.28), N("o", "सो", "so", 0.36), N("aa", "मा", "mā", 0.42), N("o", "ज्यो", "jyo", 0.4, 2400), N("i", "तिर्", "tir", 0.34, 4200), N("a", "ग", "ga", 0.28, 1100), N("a", "म", "ma", 0.26), N("a", "य", "ya", 0.42)],
  [N("r", "मृ", "mṛ", 0.32), N("o", "त्योर्", "tyor", 0.46, 4200), N("aa", "मा", "mā", 0.4), N("a", "अ", "a", 0.24), N("r", "मृ", "mṛ", 0.3), N("a", "तं", "tam", 0.4, 4200), N("a", "ग", "ga", 0.26, 1100), N("a", "म", "ma", 0.26), N("a", "य", "ya", 0.48)]
]);

const ROUTINE_STEPS = [Object.assign(G(6), { label: "Breath", line: 0 })].concat(
  block(MRITYUNJAYA_STEPS, "Mrityunjaya", 1),
  block(GAYATRI_STEPS, "Gayatri", 2),
  block(DHANVANTARI_STEPS, "Dhanvantari", 3),
  block(SARVE_STEPS, "Sarve", 4)
);

const SOUNDS = [
  {
    id: "routine",
    group: "Five shlokas",
    name: "Daily pass",
    script: "५",
    ipa: "one pass",
    recipe: "chant",
    view: "chant",
    steps: ROUTINE_STEPS,
    lines: ["Breath", "Maha Mrityunjaya", "Gayatri", "Dhanvantari", "Sarve bhavantu"],
    meaning: "A short form of the five-minute shape: one breath, then each of those four chants once. Sitting a full minute on each part is the longer practice. This button is the version you can listen through.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "dhanvantari",
    group: "Five shlokas",
    name: "Dhanvantari",
    script: "ॐ",
    ipa: "healing prayer",
    recipe: "chant",
    view: "chant",
    steps: DHANVANTARI_STEPS,
    lines: [
      "ॐ नमो भगवते वासुदेवाय धन्वन्तरये।",
      "अमृतकलश हस्ताय सर्वामय विनाशनाय।",
      "त्रैलोक्यनाथाय श्रीमहाविष्णवे नमः॥"
    ],
    meaning: "A prayer to Dhanvantari, the figure tied to Ayurveda, asking protection from illness and for well-being. That is the traditional sense.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "mrityunjaya",
    group: "Five shlokas",
    name: "Mrityunjaya",
    script: "ॐ",
    ipa: "protection",
    recipe: "chant",
    view: "chant",
    steps: MRITYUNJAYA_STEPS,
    lines: [
      "ॐ त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्।",
      "उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय मामृतात्॥"
    ],
    meaning: "We worship the three-eyed one who nourishes life. May we be released from suffering and the fear of death, the way a ripe fruit leaves its stem.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "gayatri",
    group: "Five shlokas",
    name: "Gayatri",
    script: "ॐ",
    ipa: "clarity",
    recipe: "chant",
    view: "chant",
    voice: GAYATRI_VOICE,
    steps: GAYATRI_VOICE_STEPS,
    lines: [
      "ॐ भूर्भुवः स्वः।",
      "तत्सवितुर्वरेण्यं",
      "भर्गो देवस्य धीमहि।",
      "धियो यो नः प्रचोदयात्॥"
    ],
    meaning: "May the divine light we meditate on illuminate thought and guide it toward wisdom. This button plays a real voice, not the synthesizer: Rameshvar’s public-domain pronunciation (CC0, Wikimedia Commons), pitched around 140 Hz, with a breath between the four parts.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "sarve",
    group: "Five shlokas",
    name: "Sarve",
    script: "स",
    ipa: "everyone",
    recipe: "chant",
    view: "chant",
    steps: SARVE_STEPS,
    lines: [
      "सर्वे भवन्तु सुखिनः।",
      "सर्वे सन्तु निरामयाः।",
      "सर्वे भद्राणि पश्यन्तु।",
      "मा कश्चिद्दुःखभाग्भवेत्॥"
    ],
    meaning: "May everyone be happy. May everyone be free from illness. May everyone see what is good. May nobody suffer.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "asato",
    group: "Five shlokas",
    name: "Asato ma",
    script: "अ",
    ipa: "inward",
    recipe: "chant",
    view: "chant",
    steps: ASATO_STEPS,
    lines: [
      "असतो मा सद्गमय।",
      "तमसो मा ज्योतिर्गमय।",
      "मृत्योर्मा अमृतं गमय॥"
    ],
    meaning: "Lead me from the unreal to the real, from darkness to light, and from death toward what does not die.",
    lead: CHANT_LIMIT,
    effects: CHANT_EFFECTS
  },
  {
    id: "part-a",
    group: "A, then U, then M",
    name: "A",
    script: "अ",
    ipa: "a",
    recipe: "part-a",
    view: "a",
    lead: "The first sound of ॐ, on its own. Open vowel. Both hemispheres show more beta and gamma over the sides while it plays.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "part-u",
    group: "A, then U, then M",
    name: "U",
    script: "उ",
    ipa: "u",
    recipe: "part-u",
    view: "u",
    lead: "The second sound, on its own. Lips round. Beta sits more forward, over the mouth action.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "part-m",
    group: "A, then U, then M",
    name: "M",
    script: "म्",
    ipa: "mː",
    recipe: "part-m",
    view: "m",
    lead: "The held hum, on its own. Theta and alpha gather on the midline. That is the band pattern most often reported for OM, drawn here as a teaching picture.",
    effects: HEAR.concat(SPEAK).concat([
      { region: "sma", direction: "often", source: "eeg", because: "A sustained hum is a held motor posture as well as a sound. The theta and alpha colors are the EEG summary, not a new sensor map." }
    ])
  },
  {
    id: "om",
    group: "A, then U, then M",
    name: "OM",
    script: "ॐ",
    ipa: "a-u-m",
    recipe: "aum",
    view: "aum",
    lead: "The three sounds in one breath: A, then U, then M. The two hemispheres change with each part. The MRI result is still the 2011 deactivation table. The colors are not that scan.",
    effects: OM_DOWN.concat(HEAR).concat([
      { region: "stg", direction: "path", source: "hickok", because: "OM is also a voice sound. The pilot did not report a superior-temporal activation cluster." }
    ])
  },
  {
    id: "ssss",
    group: "The OM experiment",
    name: "ssss",
    script: "स्स्स",
    ipa: "sː",
    recipe: "ssss",
    lead: "The control in the same experiment: the same long exhale, without the OM vibration. It did not deactivate the OM regions.",
    effects: HEAR.concat([
      { region: "stg", direction: "path", source: "hickok", because: "A hiss is still a speech-like noise, high in frequency." },
      { region: "premotor", direction: "speak", source: "bouchard", because: "The tongue is held in a groove for s. The paper did not map that articulator." }
    ])
  },
  {
    id: "rest",
    group: "The OM experiment",
    name: "Rest",
    script: "—",
    ipa: "silence",
    recipe: "silence",
    lead: "The comparison condition. Rest is not a blank brain. OM was quieter than rest in the limbic peaks. Silence does not mean neurons have stopped.",
    effects: []
  },
  {
    id: "a",
    group: "Sanskrit vowels",
    name: "a",
    script: "अ",
    ipa: "ə",
    recipe: "vowel:730:1090:0.7",
    lead: "Open vowel. Hearing plus the jaw-open speech action. No MRI study here shows that अ occupies more cortex than any other vowel.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "aa",
    group: "Sanskrit vowels",
    name: "ā",
    script: "आ",
    ipa: "aː",
    recipe: "vowel:710:1100:1.3",
    lead: "Long open vowel. Duration changes how long auditory cortex is driven. It does not recruit a new network.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "i",
    group: "Sanskrit vowels",
    name: "i",
    script: "इ",
    ipa: "i",
    recipe: "vowel:270:2290:0.7",
    lead: "High front vowel. The second formant is high, so the auditory detail differs from अ. The speech motor target is a fronted tongue.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "u",
    group: "Sanskrit vowels",
    name: "u",
    script: "उ",
    ipa: "u",
    recipe: "vowel:300:870:0.7",
    lead: "High back rounded vowel. Lips round. That is a lip action on the same ventral sensorimotor map, not a separate brain center.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "e",
    group: "Sanskrit vowels",
    name: "e",
    script: "ए",
    ipa: "eː",
    recipe: "vowel:530:1840:0.9",
    lead: "Mid front vowel. Same listening and speaking systems as the other vowels.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "o",
    group: "Sanskrit vowels",
    name: "o",
    script: "ओ",
    ipa: "oː",
    recipe: "vowel:570:840:0.9",
    lead: "The vowel half of OM. In the 2011 task this part lasted about 5 seconds, then continued into m.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "ka",
    group: "Sanskrit consonants",
    name: "ka",
    script: "क",
    ipa: "kə",
    recipe: "burst:1400:730:1090",
    lead: "Velar stop. Tongue body closes at the soft palate, then the vowel opens. Action: tongue body.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "ta",
    group: "Sanskrit consonants",
    name: "ta",
    script: "त",
    ipa: "t̪ə",
    recipe: "burst:4500:730:1090",
    lead: "Dental stop. Tongue tip at the teeth. MRI has not separated dental त from retroflex ट as two brain organs.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "pa",
    group: "Sanskrit consonants",
    name: "pa",
    script: "प",
    ipa: "pə",
    recipe: "burst:700:730:1090",
    lead: "Lip stop. The action is lip closure, on the same speech motor map as rounded vowels.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "ma",
    group: "Sanskrit consonants",
    name: "ma",
    script: "म",
    ipa: "mə",
    recipe: "nasal:730:1090",
    lead: "Nasal. Lips close and the soft palate lowers. The m of OM is this gesture held as a hum.",
    effects: HEAR.concat(SPEAK).concat([
      { region: "insula", direction: "path", source: "bouchard", because: "Nasal vibration is also a body sensation. The OM paper's insula peak was a deactivation during the whole chant, not a nasal-specific activation." }
    ])
  },
  {
    id: "sa",
    group: "Sanskrit consonants",
    name: "sa",
    script: "स",
    ipa: "sə",
    recipe: "fric:5500:730:1090",
    lead: "Dental fricative. High-frequency noise, close to the ssss control.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "sha",
    group: "Sanskrit consonants",
    name: "śa",
    script: "श",
    ipa: "ʃə",
    recipe: "fric:2800:730:1090",
    lead: "Palatal fricative. Lower noise band than स. Still auditory cortex plus tongue.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "shanti",
    group: "Sanskrit words",
    name: "śānti",
    script: "शान्ति",
    ipa: "ʃaːn.t̪i",
    recipe: "shanti",
    lead: "A word is a sequence of the gestures above. Listening MRI datasets time every phoneme. They do not show a private śānti region.",
    effects: HEAR.concat(SPEAK).concat([
      { region: "stg", direction: "often", source: "narratives", because: "Open story-listening MRI (Narratives, LeBel) is where word sequences are actually measured. Meaning spreads along temporal cortex. It is not a hotspot unique to Sanskrit." }
    ])
  },
  {
    id: "ram",
    group: "Sanskrit words",
    name: "rām",
    script: "राम",
    ipa: "raːm",
    recipe: "ram",
    lead: "Approximant, long vowel, nasal. Same three systems: hear it, say it, and only OM has the extra limbic finding.",
    effects: HEAR.concat(SPEAK)
  },
  {
    id: "music",
    group: "Other sound classes",
    name: "Tone",
    script: "♩",
    ipa: "pitch",
    recipe: "music",
    lead: "A simple chord. Pitch is coded in auditory cortex. Pleasant music is often also reported in ventral striatum. That is not the OM result.",
    effects: HEAR.concat([
      { region: "stg", direction: "path", source: "auditory", because: "Complex tone and melody extend through belt and parabelt auditory cortex." },
      { region: "striatum", direction: "often", source: "auditory", because: "Neurosynth's music and reward terms overlap ventral striatum across many papers. This page did not recompute that map." }
    ])
  },
  {
    id: "rhythm",
    group: "Other sound classes",
    name: "Rhythm",
    script: "⋅⋅⋅",
    ipa: "beats",
    recipe: "rhythm",
    lead: "Even taps. Timing pulls in supplementary motor cortex and cerebellum, the sound-to-action route.",
    effects: HEAR.concat([
      { region: "sma", direction: "speak", source: "hickok", because: "Keeping a beat is a motor timing action, even when you only listen." },
      { region: "cerebellum", direction: "speak", source: "hickok", because: "Cerebellum tracks intervals." },
      { region: "premotor", direction: "speak", source: "hickok", because: "Dorsal stream: sound coupled to a possible movement." }
    ])
  },
  {
    id: "knock",
    group: "Other sound classes",
    name: "Knock",
    script: "⌟",
    ipa: "impact",
    recipe: "knock",
    lead: "An action sound. Hearing an impact recruits auditory cortex and, in this literature, motor areas that recognize the gesture.",
    effects: HEAR.concat([
      { region: "stg", direction: "path", source: "hickok", because: "Environmental sounds are categorized in temporal cortex, beside speech." },
      { region: "premotor", direction: "speak", source: "hickok", because: "Recognizing an action from its sound uses the sound-to-action stream." }
    ])
  }
];
