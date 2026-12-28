#!/usr/bin/env python3
"""The Whispy Benchmark: run a speech model on the clips, score it, and update the leaderboard.

Needs Python 3.9 or newer and nothing else. See README.md for examples.
"""
import argparse, datetime, hashlib, json, platform, random, re, shlex, subprocess, sys, time, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = '1.0'
CLIPS = ROOT / 'data' / f'clips-v{VERSION}.json'
RESULTS = ROOT / 'results' / f'v{VERSION}'
VERIFIED = ROOT / 'data' / 'verified.json'
BOARD = ROOT / 'LEADERBOARD.md'
AUDIO = ROOT / 'audio'
BY_CHARACTER = {'zh', 'yue', 'ja'}
FILLER = re.compile(r'u+m+|u+h+|u+h+m+|h+m+|m+|m+h+m+|e+r+m*|a+h+|uh-?huh|huh')
SAME = {'ok': 'okay', "'kay": 'okay', 'kay': 'okay', 'mr': 'mister', 'mrs': 'missus', 'dr': 'doctor'}
SIMPLIFIED = str.maketrans(json.loads((ROOT / 'data' / 'traditional-to-simplified.json').read_text(encoding='utf-8')))
SETS = {'english': 'English', 'european': 'European languages', 'asian': 'Asian languages'}
FIELDS = {'id', 'model', 'maker', 'license', 'link', 'runtime', 'precision', 'computer', 'date', 'submitted_by', 'notes',
          'weights', 'sha256', 'command', 'training', 'affiliation'}
REQUIRED = {'id', 'model', 'maker', 'runtime', 'computer', 'date', 'submitted_by'}
# Also needed to join the leaderboard, so anyone can repeat the run and judge it fairly.
TO_SUBMIT = {'weights', 'sha256', 'command', 'training', 'affiliation'}
MIN_CLIPS = 10  # fewer than this is too few to name a leader


def tokens(text, language):
    """Turns text into the words, or characters for Chinese and Japanese, that get compared.

    Differences in style are removed from the answer key and the transcript alike, so no model is
    marked down for writing "um", for spelling out "mister", or for using Simplified characters.
    """
    if language in ('zh', 'yue'):
        text = text.translate(SIMPLIFIED)
    words = ''.join(c if c.isalnum() or c == "'" else ' ' for c in text.lower().replace('\u2019', "'")).split()
    if language == 'en':
        words = [SAME.get(word, word) for word in words if not FILLER.fullmatch(word)]
    return list(''.join(words)) if language in BY_CHARACTER else words


def distance(reference, hypothesis):
    row = list(range(len(hypothesis) + 1))
    for i, x in enumerate(reference, 1):
        new = [i]
        for j, y in enumerate(hypothesis, 1):
            new.append(min(row[j] + 1, new[j - 1] + 1, row[j - 1] + (x != y)))
        row = new
    return row[-1]


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def clips(name=None):
    return [c for c in load(CLIPS)['clips'] if name in (None, c['set'])]


def problems(result, filename=''):
    """Everything wrong with a result file. An empty list means it can be scored, or published when a file name is given."""
    if not isinstance(result, dict) or set(result) != {'about', 'transcripts'}:
        return ['the file needs exactly two parts: "about" and "transcripts". Scores are always calculated here']
    about, transcripts, found = result['about'], result['transcripts'], []
    if not isinstance(about, dict) or not isinstance(transcripts, dict):
        return ['"about" and "transcripts" must both be objects']
    found += [f'"about" is missing {field}' for field in sorted(REQUIRED | (TO_SUBMIT if filename else set())) if not about.get(field)]
    found += [f'"about" has an unknown field: {field}' for field in sorted(set(about) - FIELDS)]
    # These values are printed in a Markdown table, so they stay on one line and carry no markup. The command is not printed.
    found += [f'"{key}" must be plain text of 300 characters or fewer' for key, value in about.items() if key != 'command'
              and (not isinstance(value, str) or len(value) > 300 or re.search(r'[\n\r|<>\[\]`]', value))]
    if 'command' in about and (not isinstance(about['command'], str) or '{audio}' not in about['command']):
        found.append('"command" must be the command you ran, with {audio} where the file name went')
    found += [f'"{key}" must be an https address' for key in ('link', 'weights') if about.get(key) and not re.fullmatch(r'https://[^\s()]+', str(about[key]))]
    if about.get('sha256') and not re.fullmatch(r'[0-9a-f]{64}', str(about['sha256'])):
        found.append('"sha256" must be the 64-character SHA-256 checksum of the model file')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.-]*', str(about.get('id', ''))):
        found.append('"id" may use lowercase letters, numbers, dots and hyphens')
    if filename and Path(filename).stem != about.get('id'):
        found.append(f'the file name must match the id: {about.get("id")}.json')
    known = {c['id']: c for c in clips()}
    found += [f'unknown clip: {clip}' for clip in transcripts if clip not in known]
    found += [f'transcript for {clip} must be text' for clip, text in transcripts.items() if not isinstance(text, str)]
    covered = {known[clip]['set'] for clip in transcripts if clip in known}
    if not covered:
        found.append('there are no transcripts')
    for name in sorted(covered):
        missing = [c['id'] for c in clips(name) if c['id'] not in transcripts]
        if missing:
            found.append(f'the {name} set needs every clip. Missing {len(missing)}: {", ".join(missing[:5])}')
    return found


def score(result, name):
    """One row per clip in the set, or None when this model did not run it."""
    chosen = clips(name)
    if chosen[0]['id'] not in result['transcripts']:
        return None
    rows = {}
    for clip in chosen:
        reference = tokens(clip['reference'], clip['language'])
        rows[clip['id']] = (distance(reference, tokens(result['transcripts'][clip['id']], clip['language'])), len(reference))
    return rows


def rate(rows, ids):
    return 100 * sum(rows[i][0] for i in ids) / sum(rows[i][1] for i in ids)


def compare(scored, ids, draws=10000):
    """Rates, 95% ranges from redrawing clips, and a leader only if it beats every other model in 97.5% of draws."""
    rng = random.Random(1)
    picks = [rng.choices(range(len(ids)), k=len(ids)) for _ in range(draws)]
    drawn = {}
    for model, rows in scored.items():
        errors, lengths = zip(*(rows[i] for i in ids))
        drawn[model] = [100 * sum(errors[i] for i in pick) / sum(lengths[i] for i in pick) for pick in picks]
    low, high = int(draws * .025), int(draws * .975) - 1
    table = {model: (rate(rows, ids), sorted(drawn[model])[low], sorted(drawn[model])[high]) for model, rows in scored.items()}
    best = min(table, key=lambda model: table[model][0])
    leads = len(scored) > 1 and len(ids) >= MIN_CLIPS and all(
        sorted(a - b for a, b in zip(drawn[best], drawn[other]))[high] < 0 for other in scored if other != best)
    return table, best if leads else None


def board():
    verified = set(load(VERIFIED)['verified'])
    results = {path.stem: load(path) for path in sorted(RESULTS.glob('*.json'))}
    lines = ['# Leaderboard', '',
             f'The Whispy Benchmark, version {VERSION}. Written by `python3 bench.py board`, so please do not edit it by hand.', '',
             'Error rate, lower is better, with the 95% range beside it. **Verified** means the Whispy team ran the model. **Submitted** means someone sent the transcripts and we scored them.', '']
    for name, title in SETS.items():
        scored = {model: rows for model, result in results.items() if (rows := score(result, name))}
        if not scored:
            continue
        chosen = clips(name)
        table, leader = compare(scored, [c['id'] for c in chosen])
        names = {model: results[model]['about']['model'] for model in scored}
        order = sorted(scored, key=lambda model: table[model][0])
        lines += [f'## {title}', '', f'{len(chosen)} clips, {sum(c["seconds"] for c in chosen) / 60:.1f} minutes.'
                  + (f' Clear leader: {names[leader]}.' if leader else ' The top models are too close to call.' if len(order) > 1 else ''), '']
        if name != 'asian':  # that set mixes word and character rates, so it has no single total
            lines += ['| | Model | Error rate | 95% range | Runs on | Status |', '|---|---|---|---|---|---|']
            for place, model in enumerate(order, 1):
                about, (value, low, high) = results[model]['about'], table[model]
                label = f'[{about["model"]}]({about["link"]})' if about.get('link') else about['model']
                lines.append(f'| {place} | {label} | **{value:.1f}%** | {low:.1f} to {high:.1f} | {about["runtime"]} | {"Verified" if model in verified else "Submitted"} |')
            lines.append('')
        else:
            lines[-2] = f'{len(chosen)} clips, {sum(c["seconds"] for c in chosen) / 60:.1f} minutes. Mandarin, Cantonese and Japanese are scored by character, the rest by word.'
        groups = {}
        for clip in chosen:
            groups.setdefault(clip['category'], []).append(clip['id'])
        lines += [f'| {"Category" if name == "english" else "Language"} | Clips | ' + ' | '.join(names[m] for m in order) + ' | Clear leader |',
                  '|---|---|' + '---|' * (len(order) + 1)]
        for group, ids in groups.items():
            part, lead = compare(scored, ids)
            verdict = names[lead] if lead else 'Too few clips' if len(ids) < MIN_CLIPS else 'Too close to call'
            lines.append(f'| {group} | {len(ids)} | ' + ' | '.join(f'{part[m][0]:.1f}%' for m in order) + f' | {verdict} |')
        lines.append('')
    lines += ['## About these results', '', 'What each submitter told us. "Training overlap" lists training data from the same collections as our clips.', '',
              '| Model | Submitted by | Connection to the maker | Training overlap |', '|---|---|---|---|']
    lines += [f'| {a["model"]} | {a["submitted_by"]} | {a["affiliation"]} | {a["training"]} |' for a in (result['about'] for result in results.values())]
    lines.append('')
    return '\n'.join(lines)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as file:
        while block := file.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def cmd_fetch(args):
    wanted = {c['id']: c for c in clips()}
    AUDIO.mkdir(exist_ok=True)
    with zipfile.ZipFile(args.zip) as pack:
        for clip in wanted.values():
            data = pack.read(f'{clip["id"]}.wav')
            if hashlib.sha256(data).hexdigest() != clip['sha256']:
                sys.exit(f'{clip["id"]}.wav does not match the published clip. Download the audio pack again.')
            (AUDIO / f'{clip["id"]}.wav').write_bytes(data)
    print(f'{len(wanted)} clips are ready in audio/')


def cmd_run(args):
    if '{audio}' not in args.command:
        sys.exit('Put {audio} where the file name goes, for example: --command "my-tool {audio}"')
    out = Path(args.out or f'my-results/{args.id}.json')
    result = load(out) if out.exists() else {'about': {}, 'transcripts': {}}
    result['about'] = {'id': args.id, 'model': args.model, 'maker': args.maker, 'runtime': args.runtime,
                       'computer': args.computer or f'{platform.system()} {platform.machine()}',
                       'date': datetime.date.today().isoformat(), 'submitted_by': args.submitted_by,
                       'command': args.command.replace(str(Path.home()), '~')}
    if args.model_file:
        result['about']['sha256'] = sha256(args.model_file)
    chosen = [c for name in args.sets.split(',') for c in clips(name)]
    if not chosen:
        sys.exit(f'Choose sets from: {", ".join(SETS)}')
    audio, compute = 0, 0
    for number, clip in enumerate(chosen, 1):
        if clip['id'] in result['transcripts']:
            continue  # picks up where an interrupted run stopped
        path = AUDIO / f'{clip["id"]}.wav'
        if not path.exists() or sha256(path) != clip['sha256']:
            sys.exit(f'audio/{path.name} is missing or changed. Run: python3 bench.py fetch audio-pack.zip')
        command = [part.replace('{audio}', str(path)).replace('{language}', clip['language']) for part in shlex.split(args.command)]
        start = time.perf_counter()
        done = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
        if done.returncode:
            sys.exit(f'The command failed on {clip["id"]}:\n{done.stderr[-2000:]}')
        audio, compute = audio + clip['seconds'], compute + time.perf_counter() - start
        result['transcripts'][clip['id']] = done.stdout.strip()
        save(out, result)
        print(f'{number}/{len(chosen)} {clip["id"]}')
    if audio:
        print(f'{compute / (audio / 60):.1f} seconds for each minute of audio, including the time to start the command')
    args.file = out
    cmd_score(args)


def cmd_score(args):
    result = load(args.file)
    if found := problems(result):
        sys.exit('\n'.join(found))
    for name, title in SETS.items():
        rows = score(result, name)
        if not rows:
            continue
        groups = {}
        for clip in clips(name):
            groups.setdefault(clip['category'], []).append(clip['id'])
        print(f'\n{title}' + ('' if name == 'asian' else f': {rate(rows, list(rows)):.1f}%'))
        for group, ids in groups.items():
            print(f'  {group:<26}{rate(rows, ids):5.1f}%  {len(ids)} clips')


def cmd_check(args):
    found = [f'{path.name}: {problem}' for path in sorted(RESULTS.glob('*.json')) for problem in problems(load(path), path.name)]
    found += [f'verified.json names a missing result: {model}' for model in load(VERIFIED)['verified'] if not (RESULTS / f'{model}.json').exists()]
    if not found and BOARD.read_text(encoding='utf-8') != board():
        found.append('LEADERBOARD.md is out of date. Run: python3 bench.py board')
    if found:
        sys.exit('\n'.join(found))
    print('Every result can be scored, and the leaderboard is up to date')


def cmd_board(args):
    BOARD.write_text(board(), encoding='utf-8')
    print('Updated LEADERBOARD.md')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    fetch = commands.add_parser('fetch', help='unpack the audio pack and check every clip')
    fetch.add_argument('zip')
    fetch.set_defaults(run=cmd_fetch)
    run = commands.add_parser('run', help='transcribe the clips with your model')
    run.add_argument('--command', required=True, help='prints the transcript. {audio} is the file, {language} is a code such as en')
    for flag, text in [('id', 'short name, such as whisper-large-v3-turbo-q8'), ('model', 'full model name'), ('maker', 'who made the model'),
                       ('runtime', 'software that runs it, such as whisper.cpp 1.8'), ('submitted-by', 'your GitHub name')]:
        run.add_argument(f'--{flag}', required=True, help=text)
    run.add_argument('--computer', help='such as MacBook Air M2, 16 GB')
    run.add_argument('--model-file', help='the model file, so its checksum can be saved with the result')
    run.add_argument('--sets', default='english', help='english, european, asian, or several with commas')
    run.add_argument('--out', help='defaults to my-results/ID.json')
    run.set_defaults(run=cmd_run)
    one = commands.add_parser('score', help='score one result file')
    one.add_argument('file')
    one.set_defaults(run=cmd_score)
    commands.add_parser('board', help='rewrite LEADERBOARD.md').set_defaults(run=cmd_board)
    commands.add_parser('check', help='check every result, as GitHub does').set_defaults(run=cmd_check)
    args = parser.parse_args()
    args.run(args)


if __name__ == '__main__':
    main()
