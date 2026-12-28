# The Whispy Benchmark

**How well do speech models work on the recordings people really have?**

Most models do well on someone reading a book aloud in a studio. Real recordings have cafe noise, strong accents, whispers, phone lines and a microphone at the far end of the table. This benchmark tests models that run on your own computer on that kind of audio.

[**See the leaderboard**](LEADERBOARD.md) · [Read the results in plain words](https://usewhispy.com/benchmarks) · [Add a model](CONTRIBUTING.md)

## Test a model

You need Python 3.9 or newer. There is nothing else to install.

1. Download `audio-pack-v1.0.zip` from this repository's Releases page, then unpack it:

   ```sh
   python3 bench.py fetch audio-pack-v1.0.zip
   ```

2. Run your model. Any program works if it can print a transcript. Write `{audio}` where the file name goes:

   ```sh
   python3 bench.py run \
     --id whisper-tiny \
     --model "Whisper Tiny" --maker OpenAI \
     --runtime "whisper.cpp 1.8" --computer "MacBook Air M2, 16 GB" \
     --submitted-by your-github-name \
     --command "whisper-cli -m ggml-tiny.bin -l {language} -nt -np {audio}"
   ```

   For models in GGUF format, [`examples/run_gguf.py`](examples/run_gguf.py) is ready to use. It is how we ran every model on the board.

   Add `--sets english,european,asian` to run every language. If it stops halfway, run it again and it carries on.

3. Your score appears at the end, and the transcripts are saved in `my-results/`. To put your model on the board, follow [CONTRIBUTING.md](CONTRIBUTING.md). It also explains how results are verified and how mistakes get corrected.

## What is in it

| Set | Clips | Minutes | What it tests |
|---|---|---|---|
| English | 180 | 118.0 | Noise, accents, whispering, quiet speech, distant microphones, earnings calls, distortion, long silences, and plain reading to compare with |
| European languages | 100 | 84.7 | 24 languages, read aloud |
| Asian languages | 84 | 73.2 | Mandarin, Cantonese, Japanese, Korean, Vietnamese and Indonesian, read aloud |

## How scoring works

- **Error rate** is the number of words a model got wrong, missed or added, divided by the words actually spoken. Lower is better. Mandarin, Cantonese and Japanese are counted by character.
- Differences in style are not mistakes. Capital letters, punctuation, sounds such as "um" and "uh-huh", and "OK" against "okay" are ignored. Chinese is compared in Simplified characters, so a model may write either kind.
- Apostrophes are kept. "6" and "six" count as different.
- In our runs, no model was told which language it was hearing. Every model used its standard settings. Guessing the language is part of the job: on one accented English clip, Whisper answered in German, and that counts against it.
- **The 95% range** comes from redrawing the clips at random 10,000 times. A wide range means the clips disagree.
- A model is a **clear leader** only with 10 or more clips, and only if it beats every other model in at least 97.5% of those draws.
- Nobody sends in a score. People send transcripts, and [`bench.py`](bench.py) works out the score the same way for everyone.

## Limits

- Whispy runs this benchmark. Some of these models are free to use in the [Whispy app](https://usewhispy.com), and Whispy sells optional extras such as batch transcription. Whispy does not sell the models, and other companies made all of them. The rules are the same for every model, and every score can be recalculated from this repository.
- It scores the words only. Speaker labels are not part of it.
- The noisy clips are clean speech mixed with real recordings of cafeterias, restaurants, roads, trains, buses and stations. That lets us set the noise level exactly, and people also speak differently in a loud room.
- All the whispering comes from one person with an Irish accent.
- The earnings-call clips join several passages from the same call.
- A few sentences appear in more than one category, for example once clean and once with noise.
- The clips are public, so a model may have seen some of them in training. NVIDIA lists LibriSpeech and AMI among the training data for Parakeet v3, which Parakeet Ultra is built on. Our clips come from the test parts of both. Without any clips from those two collections, Ultra still leads the English set clearly: 14.2%, against 16.7% for Whisper Large v3 Turbo, on 58 clips.
- Meeting transcripts were typed by people, and people miss words when several others talk at once. We left out two older clips because speech was missing from their transcripts.

## Sources and licenses

The code is [MIT](LICENSE). Each clip keeps its own license, listed in [`data/clips-v1.0.json`](data/clips-v1.0.json):

| Source | License |
|---|---|
| [LibriSpeech](https://www.openslr.org/12) | CC BY 4.0 |
| [FLEURS](https://huggingface.co/datasets/google/fleurs) | CC BY 4.0 |
| [AMI Meeting Corpus](https://groups.inf.ed.ac.uk/ami/corpus/) | CC BY 4.0 |
| [DiPCo](https://huggingface.co/datasets/huckiyang/DiPCo) | CDLA-Permissive-1.0 |
| [EdAcc](https://groups.inf.ed.ac.uk/edacc/) | CC BY-SA 4.0 |
| [Earnings-22](https://github.com/revdotcom/speech-datasets/tree/main/earnings22) | CC BY-SA 4.0 |
| [DEMAND](https://zenodo.org/records/1227121) (background noise) | CC BY 4.0 |
| [Whispered-Sentences](https://huggingface.co/datasets/Hebrish/Whispered-Sentences) | CC BY 4.0 |
| [VoxPopuli](https://github.com/facebookresearch/voxpopuli) | CC0 1.0 |

We cut, joined and converted the clips to 16 kHz mono. For some we changed the volume or added silence, distortion, background noise, or a crowd made from other LibriSpeech speakers. [`tools/build_clips.py`](tools/build_clips.py) shows exactly how most of the English clips were made.

The table that turns Traditional Chinese characters into Simplified ones, [`data/traditional-to-simplified.json`](data/traditional-to-simplified.json), comes from [OpenCC](https://github.com/BYVoid/OpenCC) (Apache-2.0).

## Cite it

> Whispy. "The Whispy Benchmark, version 1.0." Results from December 28, 2026. https://usewhispy.com/benchmarks
