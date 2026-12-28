# Add to the Whispy Benchmark

## Add a model

1. Run it with `python3 bench.py run`, as shown in the [README](README.md). Run at least one full set.
2. Move your file from `my-results/` to `results/v1.0/`. Keep the name the same as its `id`.
3. In `about`, you can also add `license`, `link`, `precision` (such as `8-bit`) and `notes`. Use `notes` for anything that changes the result, such as trimming silence or giving the model a word list.
4. Run `python3 bench.py board`, then `python3 bench.py check`.
5. Open a pull request.

GitHub scores your transcripts again. If they pass, we merge them and your model shows as **Submitted**. When the Whispy team has run the model and reached a similar score, it becomes **Verified**.

### Rules

- Send exactly what the model wrote. Do not correct it.
- Use the same settings for every clip in a set.
- The model must run on a computer you control. Cloud services are outside this benchmark.
- Do not tune a model on these clips.
- Leave `data/verified.json` alone. Only maintainers change it.

Good and bad results are both welcome. A model that does badly on whispers is useful to know about.

## Suggest a clip

We need people whispering, phone calls, and people talking in real noisy places most. Open an issue with:

- a link to the recording and its license. It must allow anyone to share it, including for commercial use
- the exact words spoken, or a link to a checked transcript
- the language, and what makes it hard

Please do not send private recordings, or recordings of people who have not agreed to share them.

New clips go into the next version, so scores within one version always stay comparable.

## Report a mistake

If a reference transcript or a score looks wrong, open an issue with the clip's `id`.
