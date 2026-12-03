"""Regression checks for rendered navigation; these do not verify mathematics."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from check_wiki import Checker, HTMLAnchors, anchors


class AnchorTests(unittest.TestCase):
    def test_literal_examples_do_not_create_anchors(self):
        for text in ('`<a id="ghost"></a>`', '``<a id="ghost">`</a>``',
                     '\\<a id="ghost"></a>', '    <a id="ghost"></a>',
                     '```html\n<a id="ghost"></a>\n```', '<!-- <a id="ghost"></a> -->'):
            with self.subTest(text=text):
                self.assertNotIn('ghost', anchors(text))

    def test_actual_html_anchors_and_escaped_backslash(self):
        self.assertIn('real', anchors('<a id="real"></a>'))
        self.assertIn('named', anchors('<a name="named"></a>'))
        self.assertIn('real', anchors('\\\\<a id="real"></a>'))

    def test_setext_cannot_reinterpret_a_heading(self):
        self.assertEqual(anchors('# Extra\n---\n'), {'extra'})
        self.assertEqual(anchors('Extra\n---\n'), {'extra'})
        self.assertEqual(anchors('Extra\n=====\n---\n'), {'extra'})

    def test_duplicate_headings_and_code_in_heading(self):
        self.assertEqual(anchors('# Example `x`\n# Example `x`\n'), {'example-x', 'example-x-1'})

    def test_checker_rejects_nonrendering_fragment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            page = root / 'index.md'
            page.write_text('# Index\n`<a id="ghost"></a>`\n')
            checker = Checker(root)
            checker.local('index.md#ghost', page, 'fixture', page=True)
            self.assertTrue(checker.errors)
            checker.local('index.md#index', page, 'fixture', page=True)
            self.assertEqual(len(checker.errors), 1)

    def test_html_targets_use_html_not_markdown_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            page = root / 'index.md'
            page.write_text('# Index\n')
            (root / 'raw.html').write_text('<p>`<a id="raw"></a>`</p>')
            checker = Checker(root)
            checker.local('raw.html#raw', page, 'fixture')
            self.assertEqual(checker.errors, [])
            checker.local('raw.html#missing', page, 'fixture')
            self.assertEqual(len(checker.errors), 1)

    @unittest.skipUnless(shutil.which('pandoc'), 'Pandoc is optional rendered-HTML comparison evidence')
    def test_anchor_fixtures_against_rendered_gfm(self):
        fixtures = [('`<a id="ghost"></a>`', 'ghost'),
                    ('\\<a id="ghost"></a>', 'ghost'),
                    ('# Extra\n---\n', '-extra'),
                    ('Extra\n---\n', 'extra'),
                    ('<a id="real"></a>', 'real')]
        for text, name in fixtures:
            with self.subTest(text=text):
                run = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html'], input=text,
                                     capture_output=True, text=True, check=True, timeout=10)
                rendered = HTMLAnchors()
                rendered.feed(run.stdout)
                self.assertEqual(name in anchors(text), name in rendered.names)


if __name__ == '__main__':
    unittest.main(verbosity=2)
