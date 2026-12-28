# Leaderboard

The Whispy Benchmark, version 1.0. Written by `python3 bench.py board`, so please do not edit it by hand.

Error rate, lower is better, with the 95% range beside it. **Verified** means the Whispy team ran the model. **Submitted** means someone sent the transcripts and we scored them.

## English

56 clips, 46.6 minutes. The top models are too close to call.

| | Model | Error rate | 95% range | Runs on | Status |
|---|---|---|---|---|---|
| 1 | [Whisper Large v3 Turbo](https://huggingface.co/openai/whisper-large-v3-turbo) | **17.1%** | 12.9 to 22.2 | Whispy Desktop engine (transcribe.cpp) | Verified |
| 2 | [Parakeet Ultra](https://huggingface.co/moondream/parakeet-ultra) | **19.7%** | 13.7 to 26.7 | Whispy Desktop engine (transcribe.cpp) | Verified |
| 3 | [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | **21.8%** | 16.0 to 27.9 | Whispy Desktop engine (transcribe.cpp) | Verified |
| 4 | [Parakeet TDT 0.6B v2](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2) | **21.9%** | 15.8 to 28.8 | Whispy Desktop engine (ONNX Runtime) | Verified |

| Category | Clips | Whisper Large v3 Turbo | Parakeet Ultra | Parakeet TDT 0.6B v3 | Parakeet TDT 0.6B v2 | Clear leader |
|---|---|---|---|---|---|---|
| Studio read speech | 8 | 1.6% | 2.0% | 2.9% | 2.0% | Too few clips |
| Typical read speech | 8 | 3.7% | 1.6% | 2.8% | 2.8% | Too few clips |
| Earnings calls | 5 | 16.9% | 19.0% | 27.1% | 22.6% | Too few clips |
| Long silences | 4 | 5.7% | 2.5% | 2.5% | 2.5% | Too few clips |
| Far-field meetings | 12 | 31.2% | 37.9% | 35.7% | 40.0% | Too close to call |
| Quiet and whispered | 3 | 3.7% | 6.9% | 4.3% | 7.4% | Too few clips |
| Accented conversation | 7 | 9.7% | 10.0% | 11.5% | 11.3% | Too few clips |
| Arranged conversation | 4 | 0.0% | 0.0% | 0.3% | 0.3% | Too few clips |
| Noisy speech | 2 | 23.2% | 15.9% | 36.2% | 33.3% | Too few clips |
| Loud, clipped speech | 3 | 3.3% | 1.6% | 2.4% | 4.9% | Too few clips |

## European languages

100 clips, 84.7 minutes. The top models are too close to call.

| | Model | Error rate | 95% range | Runs on | Status |
|---|---|---|---|---|---|
| 1 | [Parakeet Ultra](https://huggingface.co/moondream/parakeet-ultra) | **11.0%** | 9.2 to 12.8 | Whispy Desktop engine (transcribe.cpp) | Verified |
| 2 | [Whisper Large v3 Turbo](https://huggingface.co/openai/whisper-large-v3-turbo) | **11.3%** | 9.4 to 13.3 | Whispy Desktop engine (transcribe.cpp) | Verified |

| Language | Clips | Parakeet Ultra | Whisper Large v3 Turbo | Clear leader |
|---|---|---|---|---|
| French | 6 | 8.7% | 10.2% | Too few clips |
| German | 6 | 6.5% | 6.5% | Too few clips |
| Spanish | 6 | 2.6% | 3.2% | Too few clips |
| Italian | 5 | 2.2% | 2.2% | Too few clips |
| Portuguese | 5 | 4.0% | 4.4% | Too few clips |
| Russian | 5 | 7.0% | 5.5% | Too few clips |
| Polish | 5 | 5.5% | 4.0% | Too few clips |
| Dutch | 5 | 6.0% | 6.1% | Too few clips |
| Ukrainian | 4 | 8.7% | 17.4% | Too few clips |
| Swedish | 4 | 12.1% | 10.7% | Too few clips |
| Czech | 4 | 6.0% | 12.0% | Too few clips |
| Romanian | 4 | 14.4% | 14.8% | Too few clips |
| Hungarian | 4 | 15.1% | 15.8% | Too few clips |
| Greek | 4 | 30.2% | 12.1% | Too few clips |
| Bulgarian | 4 | 10.5% | 12.0% | Too few clips |
| Danish | 4 | 18.7% | 12.8% | Too few clips |
| Finnish | 4 | 9.6% | 5.5% | Too few clips |
| Croatian | 3 | 17.4% | 25.3% | Too few clips |
| Slovak | 3 | 6.0% | 9.0% | Too few clips |
| Slovenian | 3 | 23.5% | 23.5% | Too few clips |
| Estonian | 3 | 16.0% | 22.1% | Too few clips |
| Latvian | 3 | 21.7% | 22.0% | Too few clips |
| Lithuanian | 3 | 29.0% | 44.4% | Too few clips |
| English | 3 | 5.7% | 6.0% | Too few clips |

## Asian languages

84 clips, 73.2 minutes. Mandarin, Cantonese and Japanese are scored by character, the rest by word.

| Language | Clips | Qwen3-ASR 1.7B | Whisper Large v3 Turbo | Clear leader |
|---|---|---|---|---|
| Mandarin | 20 | 10.4% | 17.0% | Qwen3-ASR 1.7B |
| Cantonese | 20 | 10.6% | 39.0% | Qwen3-ASR 1.7B |
| Japanese | 14 | 4.8% | 5.7% | Too close to call |
| Korean | 14 | 16.2% | 18.8% | Qwen3-ASR 1.7B |
| Vietnamese | 10 | 13.3% | 12.5% | Too close to call |
| Indonesian | 6 | 7.7% | 6.8% | Too few clips |
