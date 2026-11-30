# Sound and the listening brain

A desk for one question: which sound is tied to which brain change.

fMRI does not count neurons. It measures a blood-oxygen signal. The open OM chanting scan does not show ॐ lighting up more of the brain.

## What the OM study measured

Kalyani and colleagues scanned 12 volunteers while they chanted ॐ out loud (about 5 seconds of vowel, then 10 seconds of m), while they produced a long “ssss,” and while they rested. SPM5, family-wise error p < 0.001.

- No significant activation for OM versus rest.
- Significant deactivation in anterior cingulate, orbitofrontal cortex, hippocampus, parahippocampal gyrus, thalamus, insula, and the right amygdala.
- The hiss control did not deactivate those regions.

The peaks in `data.js` are Table 1 of that paper, Talairach coordinates. Paper: [PMC3099099](https://pmc.ncbi.nlm.nih.gov/articles/PMC3099099/).

## What the other sounds mean

Sanskrit vowels and consonants are drawn as hearing plus speaking. Hearing uses the auditory pathway. Speaking uses the sound-to-action stream (Hickok and Poeppel, 2007) and the articulator map (Bouchard and colleagues, Nature 2013). A word such as शान्ति is a sequence of those gestures. Open story-listening MRI is where phoneme sequences are actually measured:

- [Narratives, OpenNeuro ds002345](https://openneuro.org/datasets/ds002345)
- [Natural stories, OpenNeuro ds003020](https://openneuro.org/datasets/ds003020)
- [Neurosynth term “auditory”](https://neurosynth.org/analyses/terms/auditory/)

Those datasets are not copied into this folder. They are tens to hundreds of gigabytes.

## Open the desk

From the research folder:

```powershell
python -m http.server 8765
```

Then open http://127.0.0.1:8765/sound-brain/

The hosted page is https://sound-listening-brain.onrender.com/

Click a sound and the brain plays with it, seen from above as a left and a right hemisphere. A, U, and M each have their own picture. ॐ runs the three in order. The five shlokas (Dhanvantari, Maha Mrityunjaya, Gayatri, Sarve bhavantu, Asato ma) play as a synthesized chant, and Daily pass runs a short form of the breath-then-four-mantras routine. Colors are EEG bands: theta blue, alpha purple, beta pink, gamma orange. The picture is a teaching animation timed to the syllable, not a recording from a person, and not a treatment.

The tones are synthesized in the browser.
