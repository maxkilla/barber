import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
from skill_scores import hygiene

GOOD = '---\nname: x\ndescription: "Formats tables. Use when the user asks to format a table."\n---\n# X\nRun scripts/fmt.py on /home/user/data.\n'


class Hygiene(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(hygiene(GOOD), [])

    def test_body_flags(self):
        t = GOOD.replace('/home/user/data', '/Users/jdoe/data') + 'key sk-abcdefghijklmnopqrstuvwx\n'
        f = hygiene(t)
        self.assertTrue(any('home-directory' in x and 'line 6' in x for x in f))
        self.assertTrue(any('secret' in x for x in f))

    def test_description(self):
        long = '---\nname: x\ndescription: "' + 'Formats tables nicely. ' * 50 + 'Use when asked."\n---\nbody\n'
        f = hygiene(long)
        self.assertTrue(any('1024' in x for x in f))
        self.assertTrue(any('250' in x for x in f))
        self.assertTrue(any('third person' in x for x in hygiene(GOOD.replace('Formats', 'I format'))))

    def test_dir_scan(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'references')); os.makedirs(os.path.join(d, 'scripts'))
            open(os.path.join(d, 'references', 'used.md'), 'w').write('ok')
            open(os.path.join(d, 'references', 'orphan.md'), 'w').write('ok')
            open(os.path.join(d, 'scripts', 'c.py'), 'w').write('TOKEN = "ghp_' + 'a' * 36 + '"')
            f = hygiene(GOOD + 'Read references/used.md when needed.\n', d)
            self.assertTrue(any('orphan.md' in x for x in f))
            self.assertFalse(any('used.md' in x for x in f))
            self.assertTrue(any('c.py' in x and 'secret' in x for x in f))


if __name__ == '__main__':
    unittest.main()
