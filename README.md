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

   Add `--sets english,european,asian` to run every language. If it stops halfway, run it again and it carries on.

3. Your score appears at the end, and the transcripts are saved in `my-results/`. To put your model on the board, follow [CONTRIBUTING.md](CONTRIBUTING.md).

## What is in it

| Set | Clips | Minutes | What it tests |
|---|---|---|---|
| English | 56 | 46.6 | Studio and everyday reading, earnings calls, accents, distant microphones, quiet speech, crowd noise, distortion and long silences |
| European languages | 100 | 84.7 | 24 languages, read aloud |
| Asian languages | 84 | 73.2 | Mandarin, Cantonese, Japanese, Korean, Vietnamese and Indonesian, read aloud |

## How scoring works

- **Error rate** is the number of words a model got wrong, missed or added, divided by the words actually spoken. Lower is better. Mandarin, Cantonese and Japanese are counted by character.
- Capital letters and punctuation are ignored. Apostrophes are kept. "6" and "six" count as different.
- **The 95% range** comes from redrawing the clips at random 10,000 times. A wide range means the clips disagree.
- A model is a **clear leader** only with 10 or more clips, and only if it beats every other model in at least 97.5% of those draws.
- Nobody sends in a score. People send transcripts, and [`bench.py`](bench.py) works out the score the same way for everyone.

## Limits

- Whispy runs this benchmark and sells a [transcription app](https://usewhispy.com) that uses some of these models. Other companies made every model. The rules are the same for all of them, and every score can be recalculated from this repository.
- Several categories are small. Noisy speech has two clips here. Making it bigger is the first goal for the next version.
- The clips are public, so a model may have seen some of them in training.
- The first runs, from October 28, 2026, did not save the computer or every setting. Each result file says what is missing. New results must include them.

### Why the English numbers differ from usewhispy.com

The website scores 70 English clips. Fourteen of them come from sources that we cannot pass on, such as television and recordings licensed for non-commercial use. This repository has the other 56, so its English totals are a little higher. The order of the models is the same. The other languages use the same clips in both places.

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
| [VoxPopuli](https://github.com/facebookresearch/voxpopuli) | CC0 1.0 |

We cut, joined and converted the clips to 16 kHz mono. For some we changed the volume or added silence, distortion or a crowd made from other LibriSpeech speakers.

## Cite it

> Whispy. "The Whispy Benchmark, version 1.0." Results from October 28, 2026. https://usewhispy.com/benchmarks
