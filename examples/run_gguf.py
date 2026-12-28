"""Prints the transcript of one WAV file with transcribe.cpp. It runs Whisper, Parakeet, Qwen3-ASR and many other models.

    pip install transcribe-cpp numpy
    python3 bench.py run ... --command "python3 examples/run_gguf.py MODEL.gguf {audio}"

No model is told the language. Parakeet cannot take a hint, and Whisper gets stuck repeating itself on
some clips when it is told they are Cantonese.
"""
import sys, wave

import numpy as np
import transcribe_cpp

path, audio = sys.argv[1:3]
with wave.open(audio) as file:
    samples = np.frombuffer(file.readframes(file.getnframes()), dtype='<i2').astype(np.float32) / 32768
# Whisper retries hard passages with some randomness. A fixed seed makes a run repeatable.
options = {'family': transcribe_cpp.WhisperRunOptions(seed=1)} if 'whisper' in path.lower().split('/')[-1] else {}
with transcribe_cpp.Model(path) as model, model.session() as session:
    print(session.run(samples, **options).text)
