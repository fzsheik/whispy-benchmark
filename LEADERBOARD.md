# Leaderboard

The Whispy Benchmark, version 1.0. Written by `python3 bench.py board`, so please do not edit it by hand.

Error rate, lower is better, with the 95% range beside it. **Verified** means the Whispy team ran the model. **Submitted** means someone sent the transcripts and we scored them.

## English

180 clips, 118.0 minutes. Clear leader: Parakeet Ultra.

| | Model | Error rate | 95% range | Runs on | Status |
|---|---|---|---|---|---|
| 1 | [Parakeet Ultra](https://huggingface.co/moondream/parakeet-ultra) | **12.0%** | 10.4 to 13.7 | transcribe.cpp 0.6.0 | Verified |
| 2 | [Qwen3-ASR 1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B) | **14.2%** | 12.2 to 16.1 | transcribe.cpp 0.6.0 | Verified |
| 3 | [Whisper Large v3 Turbo](https://huggingface.co/openai/whisper-large-v3-turbo) | **14.8%** | 12.9 to 16.8 | transcribe.cpp 0.6.0 | Verified |
| 4 | [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | **15.1%** | 12.9 to 17.5 | transcribe.cpp 0.6.0 | Verified |

| Category | Clips | Parakeet Ultra | Qwen3-ASR 1.7B | Whisper Large v3 Turbo | Parakeet TDT 0.6B v3 | Clear leader |
|---|---|---|---|---|---|---|
| Studio read speech | 12 | 1.7% | 1.1% | 1.1% | 1.7% | Too close to call |
| Typical read speech | 12 | 3.0% | 3.5% | 4.9% | 3.8% | Too close to call |
| Noisy speech | 38 | 5.6% | 5.1% | 7.3% | 8.5% | Too close to call |
| Accented conversation | 24 | 12.2% | 13.5% | 15.6% | 12.4% | Too close to call |
| Whispered speech | 12 | 3.0% | 2.5% | 2.3% | 5.6% | Too close to call |
| Quiet speech | 12 | 3.7% | 3.7% | 4.1% | 3.1% | Too close to call |
| Far-field meetings | 30 | 19.0% | 22.6% | 23.9% | 21.4% | Parakeet Ultra |
| Earnings calls | 12 | 13.7% | 18.6% | 15.8% | 21.6% | Too close to call |
| Long silences | 12 | 2.2% | 2.0% | 5.5% | 11.4% | Too close to call |
| Loud, clipped speech | 12 | 2.9% | 2.7% | 2.7% | 2.0% | Too close to call |
| Arranged conversation | 4 | 0.3% | 0.0% | 0.0% | 14.5% | Too few clips |

## European languages

100 clips, 84.7 minutes. The top models are too close to call.

| | Model | Error rate | 95% range | Runs on | Status |
|---|---|---|---|---|---|
| 1 | [Parakeet Ultra](https://huggingface.co/moondream/parakeet-ultra) | **10.2%** | 8.6 to 11.9 | transcribe.cpp 0.6.0 | Verified |
| 2 | [Whisper Large v3 Turbo](https://huggingface.co/openai/whisper-large-v3-turbo) | **10.7%** | 8.9 to 12.6 | transcribe.cpp 0.6.0 | Verified |
| 3 | [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | **14.4%** | 12.1 to 16.8 | transcribe.cpp 0.6.0 | Verified |

| Language | Clips | Parakeet Ultra | Whisper Large v3 Turbo | Parakeet TDT 0.6B v3 | Clear leader |
|---|---|---|---|---|---|
| French | 6 | 4.8% | 6.8% | 9.3% | Too few clips |
| German | 6 | 6.9% | 6.7% | 8.9% | Too few clips |
| Spanish | 6 | 2.8% | 3.0% | 3.5% | Too few clips |
| Italian | 5 | 2.5% | 2.2% | 3.0% | Too few clips |
| Portuguese | 5 | 4.6% | 3.6% | 5.0% | Too few clips |
| Russian | 5 | 7.0% | 5.2% | 7.3% | Too few clips |
| Polish | 5 | 5.5% | 4.3% | 6.9% | Too few clips |
| Dutch | 5 | 5.4% | 6.0% | 7.4% | Too few clips |
| Ukrainian | 4 | 6.7% | 9.1% | 6.4% | Too few clips |
| Swedish | 4 | 12.4% | 12.8% | 17.0% | Too few clips |
| Czech | 4 | 5.7% | 11.0% | 8.4% | Too few clips |
| Romanian | 4 | 14.4% | 14.8% | 20.1% | Too few clips |
| Hungarian | 4 | 14.8% | 16.1% | 15.8% | Too few clips |
| Greek | 4 | 30.2% | 15.5% | 32.9% | Too few clips |
| Bulgarian | 4 | 10.5% | 12.0% | 12.4% | Too few clips |
| Danish | 4 | 18.3% | 14.7% | 24.2% | Too few clips |
| Finnish | 4 | 9.6% | 4.8% | 9.9% | Too few clips |
| Croatian | 3 | 11.5% | 20.1% | 28.6% | Too few clips |
| Slovak | 3 | 5.3% | 9.0% | 10.2% | Too few clips |
| Slovenian | 3 | 23.5% | 23.5% | 25.7% | Too few clips |
| Estonian | 3 | 16.0% | 22.1% | 17.2% | Too few clips |
| Latvian | 3 | 21.4% | 21.4% | 39.3% | Too few clips |
| Lithuanian | 3 | 22.2% | 42.5% | 35.7% | Too few clips |
| English | 3 | 5.1% | 5.3% | 20.2% | Too few clips |

## Asian languages

84 clips, 73.2 minutes. Mandarin, Cantonese and Japanese are scored by character, the rest by word.

| Language | Clips | Qwen3-ASR 1.7B | Whisper Large v3 Turbo | Clear leader |
|---|---|---|---|---|
| Mandarin | 20 | 11.3% | 11.3% | Too close to call |
| Cantonese | 20 | 7.5% | 10.4% | Qwen3-ASR 1.7B |
| Japanese | 14 | 4.9% | 4.1% | Too close to call |
| Korean | 14 | 16.2% | 18.9% | Qwen3-ASR 1.7B |
| Vietnamese | 10 | 14.1% | 9.0% | Too close to call |
| Indonesian | 6 | 8.5% | 8.3% | Too few clips |

## About these results

What each submitter told us. "Training overlap" lists training data from the same collections as our clips.

| Model | Submitted by | Connection to the maker | Training overlap |
|---|---|---|---|
| Parakeet TDT 0.6B v3 | Whispy | None | The model card lists LibriSpeech, AMI and European Parliament speech. Our LibriSpeech and AMI clips come from the test parts of those collections. |
| Parakeet Ultra | Whispy | None. Whispy Desktop offers this model. | Built from Parakeet TDT 0.6B v3, so the same overlap. The model card does not list the data added after that. |
| Qwen3-ASR 1.7B | Whispy | None. Whispy Desktop offers this model. | Unknown. The model card does not list its training data. |
| Whisper Large v3 Turbo | Whispy | None. Whispy Desktop offers this model. | Unknown. OpenAI does not list its training data. |
