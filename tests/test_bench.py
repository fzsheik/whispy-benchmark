import copy, sys, tempfile, unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bench

TURBO = bench.RESULTS / 'whisper-large-v3-turbo-q8.json'


class Scoring(unittest.TestCase):
    def test_words_and_characters(self):
        self.assertEqual(bench.tokens("Don't STOP, now!", 'en'), ["don't", 'stop', 'now'])
        self.assertEqual(bench.tokens('你好，世界', 'zh'), ['你', '好', '世', '界'])

    def test_style_differences_are_not_mistakes(self):
        self.assertEqual(bench.tokens('Ummm, OK Mr. Smith, uh-huh, er', 'en'), ['okay', 'mister', 'smith'])
        self.assertEqual(bench.tokens('error mum a her', 'en'), ['error', 'mum', 'a', 'her'])
        self.assertEqual(bench.tokens('um', 'de'), ['um'])  # a real German word
        self.assertEqual(bench.tokens('滅火', 'yue'), bench.tokens('灭火', 'yue'))

    def test_counts_wrong_missed_and_added_words(self):
        self.assertEqual(bench.distance('a b c'.split(), 'a x c'.split()), 1)
        self.assertEqual(bench.distance('a b c'.split(), 'a c'.split()), 1)
        self.assertEqual(bench.distance('a b c'.split(), 'a b b c d'.split()), 2)
        self.assertEqual(bench.distance(['a'], []), 1)

    def test_a_small_category_never_has_a_leader(self):
        few = {str(i): (0, 10) for i in range(bench.MIN_CLIPS - 1)}
        many = {str(i): (0, 10) for i in range(bench.MIN_CLIPS)}
        worse = lambda rows: {i: (5, 10) for i in rows}
        self.assertIsNone(bench.compare({'a': few, 'b': worse(few)}, list(few))[1])
        self.assertEqual(bench.compare({'a': many, 'b': worse(many)}, list(many))[1], 'a')
        self.assertIsNone(bench.compare({'a': many, 'b': many}, list(many))[1])


class Submissions(unittest.TestCase):
    def setUp(self):
        self.result = bench.load(TURBO)

    def test_every_published_result_is_valid(self):
        for path in bench.RESULTS.glob('*.json'):
            self.assertEqual(bench.problems(bench.load(path), path.name), [])

    def rejects(self, change, words):
        result = copy.deepcopy(self.result)
        change(result)
        self.assertIn(words, ' '.join(bench.problems(result, TURBO.name)))

    def test_rejects_bad_files(self):
        self.rejects(lambda r: r.update(score=1.0), 'exactly two parts')
        self.rejects(lambda r: r['about'].update(verified='yes'), 'unknown field')
        self.rejects(lambda r: r['transcripts'].pop('clean_01'), 'Missing 1: clean_01')
        self.rejects(lambda r: r['transcripts'].update(made_up='hi'), 'unknown clip')
        self.rejects(lambda r: r['transcripts'].update(clean_01=None), 'must be text')
        self.rejects(lambda r: r['about'].update(id='other'), 'file name must match')
        self.rejects(lambda r: r['about'].update(model='A | **99** |\n'), 'plain text')
        self.rejects(lambda r: r['about'].update(link='javascript:alert(1)'), 'https address')
        self.rejects(lambda r: r['about'].pop('computer'), 'missing computer')
        self.rejects(lambda r: r['about'].pop('training'), 'missing training')
        self.rejects(lambda r: r['about'].update(sha256='abc'), 'checksum')
        self.rejects(lambda r: r['about'].update(command='my-tool'), '{audio}')

    def test_scoring_your_own_run_needs_no_disclosures(self):
        for field in bench.TO_SUBMIT:
            self.result['about'].pop(field)
        self.assertEqual(bench.problems(self.result), [])


class Running(unittest.TestCase):
    def test_run_saves_transcripts_that_score_the_same(self):
        """Replays saved transcripts through the real command runner, with stand-in audio files."""
        chosen = bench.clips('english')[:3]
        saved = bench.load(TURBO)['transcripts']
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for clip in chosen:
                (folder / f'{clip["id"]}.wav').write_text(saved[clip['id']], encoding='utf-8')
                clip['sha256'] = bench.sha256(folder / f'{clip["id"]}.wav')
            args = Namespace(command=f'"{sys.executable}" -c "import sys; sys.stdout.reconfigure(encoding=\'utf-8\'); print(open(sys.argv[1], encoding=\'utf-8\').read())" {{audio}}',
                             id='replay', model='Replay', maker='Test', runtime='Python', computer=None, submitted_by='test', model_file=folder / f'{chosen[0]["id"]}.wav', sets='english', out=str(folder / 'replay.json'))
            with mock.patch.object(bench, 'AUDIO', folder), mock.patch.object(bench, 'clips', lambda name=None: chosen), redirect_stdout(StringIO()):
                bench.cmd_run(args)
                about = bench.load(args.out)['about']
                self.assertEqual(about['sha256'], chosen[0]['sha256'])
                self.assertNotIn(str(Path.home()), about['command'])
                (folder / f'{chosen[0]["id"]}.wav').write_text('changed')
                (folder / 'replay.json').unlink()
                with self.assertRaises(SystemExit):
                    bench.cmd_run(args)

    def test_leaderboard_is_current(self):
        self.assertEqual(bench.BOARD.read_text(encoding='utf-8'), bench.board())


if __name__ == '__main__':
    unittest.main()
