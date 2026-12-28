"""Builds the English clips of version 1.0. It fetches only the seconds it needs from each source.

    pip install numpy soundfile pyarrow fsspec aiohttp requests
    python3 tools/build_clips.py OUTPUT_FOLDER

Writes OUTPUT_FOLDER/audio/*.wav and OUTPUT_FOLDER/new-clips.json. Clips that already exist are skipped.
"""
import io, json, re, sys, time, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fsspec
import numpy as np
import pyarrow.parquet as pq
import soundfile as sf

OUT = Path(sys.argv[1])
(OUT / 'audio').mkdir(parents=True, exist_ok=True)
SR = 16000
HF = 'https://huggingface.co/datasets'
AMI = 'https://groups.inf.ed.ac.uk/ami/AMICorpusMirror/amicorpus'
MANIFEST = OUT / 'new-clips.json'
manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
have = {c['id'] for c in manifest}
rng = np.random.default_rng(110)
NUMBER = re.compile(r'\d|\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|first|second|third)\b', re.I)


def get(url, headers=None, tries=7):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=90) as response:
                return response.read()
        except Exception as error:
            if attempt == tries - 1:
                raise
            time.sleep((20 if '429' in str(error) else 2) * (attempt + 1))


def rows(dataset, config, split, offset, length):
    out = []
    while len(out) < length:
        query = urllib.parse.urlencode({'dataset': dataset, 'config': config, 'split': split, 'offset': offset + len(out), 'length': min(100, length - len(out))})
        batch = [r['row'] for r in json.loads(get(f'https://datasets-server.huggingface.co/rows?{query}'))['rows']]
        if not batch:
            break
        out += batch
    return out


def table(dataset, prefix, columns):
    """Reads chosen columns straight from storage, in dataset order."""
    files = json.loads(get(f'https://huggingface.co/api/datasets/{dataset}/tree/main/data'))
    out = []
    for path in sorted(f['path'] for f in files if f['path'].split('/')[-1].startswith(prefix)):
        with fsspec.open(f'{HF}/{dataset}/resolve/main/{path}', block_size=2 ** 20) as remote:
            out += pq.ParquetFile(remote).read(columns=columns).to_pylist()
    return out


def stretch(dataset, folder, prefix, start, count):
    """Reads `count` rows from row `start`, sound included, fetching only the blocks that hold them."""
    files = json.loads(get(f'https://huggingface.co/api/datasets/{dataset}/tree/main/{folder}'))
    out, at = [], 0
    for path in sorted(f['path'] for f in files if f['path'].split('/')[-1].startswith(prefix)):
        with fsspec.open(f'{HF}/{dataset}/resolve/main/{path}', block_size=2 ** 20) as remote:
            file = pq.ParquetFile(remote)
            for group in range(file.num_row_groups):
                size = file.metadata.row_group(group).num_rows
                if at < start + count and at + size > start:
                    out += file.read_row_group(group).to_pylist()[max(0, start - at):start + count - at]
                at += size
        if at >= start + count:
            break
    return out


def decode(blob):
    x, rate = sf.read(io.BytesIO(blob), dtype='float32')
    return resample(x.mean(axis=1) if x.ndim > 1 else x, rate)


def resample(x, rate):
    if rate == SR:
        return x.astype(np.float32)
    n = int(round(len(x) * SR / rate))  # band-limited, by cropping the spectrum
    spectrum = np.fft.rfft(x)[:n // 2 + 1]
    return (np.fft.irfft(spectrum, n) * n / len(x)).astype(np.float32)


def audio(row):
    sound = row['audio']
    return decode(sound['bytes'] if isinstance(sound, dict) else get(sound[0]['src']))


def audios(items):
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(audio, items))


def wav_part(url, start, end):
    """Reads start to end seconds of a 16 kHz 16-bit mono WAV without downloading the rest."""
    head = get(url, {'Range': 'bytes=0-4095'})
    at = head.index(b'fmt ')
    channels, rate = int.from_bytes(head[at + 10:at + 12], 'little'), int.from_bytes(head[at + 12:at + 16], 'little')
    bits, data = int.from_bytes(head[at + 22:at + 24], 'little'), head.index(b'data') + 8
    assert (channels, rate, bits) == (1, SR, 16), (url, channels, rate, bits)
    first, last = data + int(start * SR) * 2, data + int(end * SR) * 2 - 1
    return np.frombuffer(get(url, {'Range': f'bytes={first}-{last}'}), dtype='<i2').astype(np.float32) / 32768


def level(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x, dtype=np.float64))) + 1e-12)


def at_level(x, db):
    return (x * 10 ** ((db - level(x)) / 20)).astype(np.float32)


def hiss(count, db):
    return (rng.standard_normal(int(count)) * 10 ** (db / 20)).astype(np.float32)


def join(parts, gap, floor=-70):
    out = [hiss(0.5 * SR, floor)]
    for part in parts:
        out += [part, hiss(gap * SR, floor)]
    return np.concatenate(out)


def mix(speech, noise, snr):
    noise = np.tile(noise, len(speech) // len(noise) + 1)[:len(speech)]
    out = speech + at_level(noise, level(speech) - snr)
    peak = np.abs(out).max()
    return out / peak * 0.9 if peak > 0.99 else out


def add(name, category, source, license, reference, x, notes):
    if name in have:
        return
    sf.write(OUT / 'audio' / f'{name}.wav', np.clip(x, -1, 1), SR, subtype='PCM_16')
    manifest.append({'id': name, 'set': 'english', 'category': category, 'language': 'en', 'source': source, 'license': license,
                     'seconds': round(len(x) / SR, 2), 'reference': ' '.join(reference.split()), 'notes': notes})
    have.add(name)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    print(f'{name}: {len(x) / SR:.0f}s', flush=True)


def wants(prefix, count):
    return any(f'{prefix}_{i:02d}' not in have for i in range(1, count + 1))


# ---- LibriSpeech: one speaker per clip, no numbers, so digits against words cannot change a score
def speakers(config, total):
    found = {}
    for row in rows('openslr/librispeech_asr', config, 'test', 0, total):
        if not NUMBER.search(row['text']) and 9 <= len(row['text'].split()) <= 32:
            found.setdefault(row['speaker_id'], []).append(row)
    return [group for _, group in sorted(found.items()) if len(group) >= 8]


LIBRI = 'openslr/librispeech_asr ({}, test)'
if any(wants(*x) for x in [('studio', 4), ('typical', 4), ('quiet_low_new', 9), ('silence', 8), ('loud_new', 9), ('noise', 36)]):
    clean, other = speakers('clean', 2620), speakers('other', 2939)
    print(len(clean), 'clean speakers', len(other), 'other speakers', flush=True)

    def speech(pool, index, count, gap=0.4, floor=-80):
        """`index` walks the speakers, then takes later sentences, so no sentence is used twice."""
        group = pool[index % len(pool)]
        turn = index // len(pool)
        picks = group[turn * 2:turn * 2 + count]
        assert len(picks) == count, (index, count)
        return [at_level(x, -24) for x in audios(picks)], ' '.join(p['text'] for p in picks)

    use = iter(range(1000))
    for i in range(1, 5):
        parts, text = speech(clean, next(use), 2)
        add(f'studio_{i:02d}', 'Studio read speech', LIBRI.format('clean'), 'CC BY 4.0', text, join(parts, 0.4), 'Two sentences from one speaker.')
    hard = iter(range(1000))
    for i in range(1, 5):
        parts, text = speech(other, next(hard), 2)
        add(f'typical_{i:02d}', 'Typical read speech', LIBRI.format('other'), 'CC BY 4.0', text, join(parts, 0.4), 'Two harder sentences from one speaker.')
    for i, db in enumerate([-42, -46, -50] * 3, 1):
        parts, text = speech(other, next(hard), 2)
        x = at_level(join(parts, 1.5, -90), db)
        add(f'quiet_low_new_{i:02d}', 'Quiet speech', LIBRI.format('other') + ', made quieter', 'CC BY 4.0', text, x + hiss(len(x), -66), f'Speech at {db} dBFS over a -66 dBFS hiss.')
    for i, gap in enumerate([8, 12, 16, 20, 8, 12, 16, 20], 1):
        parts, text = speech(clean, next(use), 2)
        x = np.concatenate([parts[0], hiss(gap * SR, -55 if i > 4 else -90), parts[1], hiss(gap * SR, -55 if i > 4 else -90)])
        add(f'silence_{i:02d}', 'Long silences', LIBRI.format('clean') + ' + gaps', 'CC BY 4.0', text, x, f'Two sentences, each followed by {gap} seconds without speech.')
    for i in range(1, 10):
        parts, text = speech(clean, next(use), 2)
        x = join(parts, 0.4, -80)
        gain = [15, 20, 25][(i - 1) % 3]
        x = np.clip(x * 10 ** (gain / 20), -1, 1) if i <= 5 else np.tanh(x * 10 ** ((gain + 5) / 20))
        add(f'loud_new_{i:02d}', 'Loud, clipped speech', LIBRI.format('clean') + ', overdriven', 'CC BY 4.0', text, x * 0.98, f'{gain} dB too loud for the recorder.')

    # ---- Real background recordings from DEMAND, mixed with speech at a known level
    places = [('PCAFETER', 'a busy cafeteria'), ('PRESTO', 'a restaurant'), ('STRAFFIC', 'a busy road'), ('TMETRO', 'a metro train'), ('TBUS', 'a bus'), ('PSTATION', 'a train station')]
    number = 0
    for place, words in places:
        noise = None
        for take in range(6):
            number += 1
            snr = [10, 5, 0][take % 3]
            pool, order, config = (clean, use, 'clean') if take < 3 else (other, hard, 'other')
            index = next(order)
            if f'noise_{number:02d}' in have:
                continue
            if noise is None:
                with fsspec.open(f'https://zenodo.org/records/1227121/files/{place}_16k.zip', block_size=2 ** 20) as remote, zipfile.ZipFile(remote) as pack:
                    noise, rate = sf.read(io.BytesIO(pack.read(next(n for n in pack.namelist() if n.endswith('ch01.wav')))), dtype='float32')
                    assert rate == SR
            parts, text = speech(pool, index, 2)
            x = join(parts, 0.4, -90)
            begin = (take * 45 + 5) * SR
            add(f'noise_{number:02d}', 'Noisy speech', LIBRI.format(config) + f' + DEMAND {place}', 'CC BY 4.0', text, mix(x, noise[begin:begin + 40 * SR], snr),
                f'Speech mixed with a real recording of {words}, {snr} dB quieter than the voice.' if snr else f'Speech mixed with a real recording of {words}, as loud as the voice.')


# ---- Real whispering
if wants('whisper', 12):
    takes = [r for r in table('Hebrish/Whispered-Sentences', '', ['id', 'text', 'duration_s', 'audio'])
             if not NUMBER.search(r['text']) and r['text'].isascii() and 7 <= len(r['text'].split()) <= 30 and r['duration_s'] <= 20]
    seen, unique = set(), []
    for row in sorted(takes, key=lambda r: r['id']):
        if row['text'] not in seen:
            seen.add(row['text'])
            unique.append(row)
    print(len(unique), 'whispered sentences', flush=True)
    for i in range(1, 13):
        picks = unique[(i - 1) * 4:i * 4]
        if len(picks) == 4:
            add(f'whisper_{i:02d}', 'Whispered speech', 'Hebrish/Whispered-Sentences', 'CC BY 4.0', ' '.join(p['text'] for p in picks), join([decode(p['audio']['bytes']) for p in picks], 0.6, -75), 'Four whispered sentences on a phone. One speaker with an Irish accent.')


# ---- Accents: one stretch from each conversation outside the first test set
def clean(text):
    return re.sub(r'\[[^\]]*\]|<[^>]*>|\([^)]*\)', ' ', text)


if wants('accent', 17):
    lines = table('edinburghcstr/edacc', 'test-', ['speaker', 'accent'])
    assert len(lines) == 9289, len(lines)
    talks = {}
    for index, row in enumerate(lines):
        talks.setdefault(row['speaker'].rsplit('-', 1)[0], []).append(index)
    used = {'EDACC-C29', 'EDACC-C36', 'EDACC-C42', 'EDACC-C47', 'EDACC-C48', 'EDACC-C59'}
    ranked, heard = [], set()
    for talk, spots in sorted(talks.items()):
        accents = sorted({lines[s]['accent'] for s in spots})
        if talk not in used and len(spots) >= 60:
            ranked.append((sum(a in heard for a in accents), talk, spots, accents))
            heard.update(accents)
    number = 0
    for _, talk, spots, accents in sorted(ranked, key=lambda r: r[:2])[:17]:
        number += 1
        if f'accent_{number:02d}' in have:
            continue
        first = spots[len(spots) // 3]
        fresh = [r for r in stretch('edinburghcstr/edacc', 'data', 'test-', first, 45) if r['speaker'].startswith(talk) and 'IGNORE_TIME' not in r['text']]
        parts, texts, total = [], [], 0
        for at in range(0, len(fresh), 8):
            for row, x in zip(fresh[at:at + 8], audios(fresh[at:at + 8])):
                if total < 55:
                    parts.append(x)
                    texts.append(row['text'])
                    total += len(x) / SR
            if total >= 55:
                break
        add(f'accent_{number:02d}', 'Accented conversation', f'edinburghcstr/edacc (test) {talk}', 'CC BY-SA 4.0', clean(' '.join(texts)), join(parts, 0.25), f'Two people on a video call. Accents: {" and ".join(accents)}.')


# ---- Earnings calls outside the first test set
if wants('earnings', 7):
    number, offset, old = 0, 6000, {'4483589'}
    while number < 7 and offset < 57000:
        batch = stretch('distil-whisper/earnings22', 'chunked', 'test-', offset, 40)
        call = [r for r in batch if r['file_id'] == batch[0]['file_id']]
        if len(call) >= 25 and call[0]['file_id'] not in old:
            old.add(call[0]['file_id'])
            number += 1
            if f'earnings_{number:02d}' not in have:
                parts, texts, total = [], [], 0
                for row, x in zip(call, audios(call)):
                    if total < 80:
                        parts.append(x)
                        texts.append(row['transcription'])
                        total += len(x) / SR
                add(f'earnings_{number:02d}', 'Earnings calls', 'distil-whisper/earnings22 (chunked, test)', 'CC BY-SA 4.0', clean(' '.join(texts)), np.concatenate(parts), f'Real company call {call[0]["file_id"]}.')
        offset += 6500


# ---- Meetings recorded by one microphone in the room
def window(segments, used, low=55, high=95, overlap=6.0):
    """A stretch that starts and ends in silence, has little talking over each other, and has every word transcribed."""
    for i in range(20, len(segments)):
        start = segments[i][0]
        if max(s[1] for s in segments[:i]) > start - 0.3 or any(a - 5 < start < b + 5 or a - 5 < start + low < b + 5 for a, b in used):
            continue
        for j in range(i + 5, len(segments) - 1):
            end = max(s[1] for s in segments[i:j + 1])
            if end - start > high:
                break
            inside = segments[i:j + 1]
            both, reach = 0, inside[0][1]
            for s in inside[1:]:
                both += max(0, min(reach, s[1]) - s[0])
                reach = max(reach, s[1])
            spoken = sum(s[1] - s[0] for s in inside)
            if end - start >= low and segments[j + 1][0] > end + 0.3 and both <= overlap and spoken > 0.6 * (end - start) and not any('unintelligible' in s[2] for s in inside):
                return start, end, ' '.join(s[2] for s in inside)
    return None


if wants('meeting', 16):
    path = OUT / 'ami-text.json'
    if not path.exists():
        found = []
        for part in range(4):
            with fsspec.open(f'{HF}/edinburghcstr/ami/resolve/main/sdm/test-0000{part}-of-00004.parquet', block_size=2 ** 20) as remote:
                found += pq.ParquetFile(remote).read(columns=['meeting_id', 'text', 'begin_time', 'end_time']).to_pylist()
        path.write_text(json.dumps(found))
    lines = json.loads(path.read_text())
    before = {'ES2004a': [(29, 116)], 'IS1009a': [(90, 189)], 'TS3003a': [(263, 363)], 'EN2002b': [(24, 125)], 'ES2004c': [(191, 290)], 'IS1009b': [(479, 575)], 'TS3003c': [(180, 268)], 'EN2002c': [(359, 420)]}
    for number, meeting in enumerate(sorted({r['meeting_id'] for r in lines}), 1):
        if f'meeting_{number:02d}' in have:
            continue
        segments = sorted((r['begin_time'], r['end_time'], r['text']) for r in lines if r['meeting_id'] == meeting)
        spot = window(segments, before.get(meeting, [])) or window(segments, before.get(meeting, []), overlap=14)
        if spot:
            add(f'meeting_{number:02d}', 'Far-field meetings', f'AMI {meeting} Array1-01, {spot[0]:.2f} to {spot[1]:.2f} s', 'CC BY 4.0', clean(spot[2]),
                wav_part(f'{AMI}/{meeting}/audio/{meeting}.Array1-01.wav', spot[0] - 0.2, spot[1] + 0.2), 'A real meeting room, recorded by a microphone on the table.')
        else:
            print('no clean stretch in', meeting, flush=True)

if wants('dinner', 5):
    seconds = lambda t: sum(float(x) * m for x, m in zip(t.split(':'), (3600, 60, 1)))
    before = {'S02': [(0, 82)], 'S04': [(501, 575)], 'S05': [(137, 212)]}
    for number, (session, device) in enumerate([('S02', 'U02'), ('S04', 'U03'), ('S05', 'U05'), ('S09', 'U04'), ('S10', 'U05')], 1):
        if f'dinner_{number:02d}' in have:
            continue
        lines = json.loads(get(f'{HF}/huckiyang/DiPCo/resolve/main/transcriptions/dev/{session}.json'))
        segments = sorted((seconds(r['start_time'][device]), seconds(r['end_time'][device]), r['words']) for r in lines)
        spot = window(segments, before.get(session, []), 45, 95, 10) or window(segments, before.get(session, []), 40, 95, 20)
        if spot:
            add(f'dinner_{number:02d}', 'Far-field meetings', f'DiPCo {session} {device}.CH1, {spot[0]:.2f} to {spot[1]:.2f} s', 'CDLA-Permissive-1.0', clean(spot[2]),
                wav_part(f'{HF}/huckiyang/DiPCo/resolve/main/audio/dev/{session}_{device}.CH1.wav', spot[0] - 0.2, spot[1] + 0.2), 'Four people at a dinner table, recorded from a device across the room.')
        else:
            print('no clean stretch in', session, flush=True)
print(len(manifest), 'new clips')
