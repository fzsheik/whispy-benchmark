# Add to the Whispy Benchmark

Good and bad results are both welcome. A model that does badly on whispers is useful to know about.

## Add a model

1. Run it with `python3 bench.py run`, as shown in the [README](README.md). Run at least one full set. Add `--model-file path/to/model` to save the model's checksum.
2. Move your file from `my-results/` to `results/v1.0/`. Keep the name the same as its `id`.
3. In `about`, fill in the fields below.
4. Run `python3 bench.py board`, then `python3 bench.py check`.
5. Open a pull request with only your result file and `LEADERBOARD.md` in it.

| Field | What to write |
|---|---|
| `weights` | The https address of the exact model file, at a fixed version |
| `sha256` | Its checksum. `--model-file` fills this in. If the model has several files, use the largest and name the others in `notes` |
| `command` | The command you ran. `bench.py run` fills this in, so check it for anything private |
| `training` | Any training data that comes from [the same collections as our clips](README.md#sources-and-licenses). Write "None" or "Unknown" if that is the case |
| `affiliation` | Your connection to whoever made the model, such as "Employee". Write "None" if there is none |
| `license`, `link`, `precision`, `notes` | Optional. Use `notes` for anything that changes the result, such as trimming silence, a language hint or a word list |

### Rules

- Send exactly what the model wrote. Do not correct it.
- Use the same settings for every clip in a set.
- Do not choose the best of several runs. If the model gives different answers each time, fix the seed or send the first run, and say so in `notes`.
- The model must run on a computer you control, and anyone must be able to download it. Cloud services are outside this benchmark.
- Do not train or tune a model on these clips. A model trained on the exact clips we use cannot join the leaderboard.
- Leave `data/verified.json` alone. Only maintainers change it.

## How results are checked

1. **Submitted.** GitHub scores the transcripts again. If they pass and the fields are filled in, we merge them.
2. **Verified.** The Whispy team downloads the same model file, checks its checksum and runs your command on our own computer. The result is Verified when our error rate is within 0.5 points of yours on the English and European totals, and within 1 point on each Asian language.

If our numbers are further apart, we post both in the pull request and look for the cause with you. The result stays Submitted until it is settled. A result we cannot repeat, or one that breaks the rules, is removed, and [CHANGELOG.md](CHANGELOG.md) says why.

## Conflicts of interest

- People who make a model may submit it. Their connection is shown on the leaderboard.
- Whispy runs this benchmark, and Whispy Desktop offers three of the models on the board. Whispy's own results follow the same rules and use the same script, and anyone can rerun them and challenge them.
- Nobody can pay to be added, removed, verified or ranked.

## Suggest a clip

We need people whispering, phone calls, and people talking in real noisy places most. Use the [clip form](https://github.com/fzsheik/whispy-benchmark/issues/new?template=clip.yml). A clip needs:

- a license that allows anyone to share it, including for commercial use
- the exact words spoken, checked by a person
- the agreement of the people recorded

Please do not send private recordings.

## Report a mistake

If an answer key or a score looks wrong, use the [mistake form](https://github.com/fzsheik/whispy-benchmark/issues/new?template=mistake.yml) with the clip's `id`. We listen to the clip and answer in the issue. We do not change an answer key because a model disagrees with it, only because the recording does.

## Versions and corrections

- The clips, answer keys and scoring rules are fixed within a version, so its scores always stay comparable.
- A wrong answer key or scoring bug is fixed in a small version, such as 1.0.1. Every result is scored again from its saved transcripts.
- New clips or new scoring rules make a new version, such as 1.1. Models need to run the new clips to appear on its board.
- Old versions stay in this repository, and every change is listed in [CHANGELOG.md](CHANGELOG.md).
