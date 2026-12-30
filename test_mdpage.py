import tempfile
import unittest
from pathlib import Path

import mdpage


class InlineTests(unittest.TestCase):
    def test_bold_and_italic(self):
        self.assertEqual(mdpage.render("**heavy** and *light*"), "<p><strong>heavy</strong> and <em>light</em></p>")

    def test_code_span_is_not_touched_by_the_other_rules(self):
        self.assertEqual(mdpage.render("`a **b** c`"), "<p><code>a **b** c</code></p>")

    def test_a_link_keeps_its_address(self):
        self.assertEqual(
            mdpage.render("[the docs](https://example.com/a?b=1&c=2)"),
            '<p><a href="https://example.com/a?b=1&amp;c=2">the docs</a></p>',
        )

    def test_html_in_the_text_is_escaped(self):
        self.assertEqual(mdpage.render("<script>alert(1)</script>"), "<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>")

    def test_a_quote_in_an_address_is_escaped(self):
        self.assertIn("&quot;", mdpage.render('[x](https://example.com/"onmouseover)' ))


class BlockTests(unittest.TestCase):
    def test_headings_of_every_level(self):
        self.assertEqual(mdpage.render("# one"), "<h1>one</h1>")
        self.assertEqual(mdpage.render("### three"), "<h3>three</h3>")

    def test_lines_of_one_paragraph_join_up(self):
        self.assertEqual(mdpage.render("first line\nsecond line"), "<p>first line second line</p>")

    def test_two_paragraphs_stay_two(self):
        self.assertEqual(mdpage.render("one\n\ntwo"), "<p>one</p>\n<p>two</p>")

    def test_an_unordered_list(self):
        self.assertEqual(mdpage.render("- one\n- two"), "<ul><li>one</li><li>two</li></ul>")

    def test_an_ordered_list(self):
        self.assertEqual(mdpage.render("1. first\n2. second"), "<ol><li>first</li><li>second</li></ol>")

    def test_a_list_then_a_paragraph(self):
        self.assertEqual(mdpage.render("- item\n\nafter"), "<ul><li>item</li></ul>\n<p>after</p>")

    def test_a_blockquote(self):
        self.assertEqual(mdpage.render("> said quietly"), "<blockquote><p>said quietly</p></blockquote>")

    def test_a_rule(self):
        self.assertEqual(mdpage.render("---"), "<hr>")

    def test_a_fenced_block_keeps_its_language_and_escapes_code(self):
        rendered = mdpage.render("```python\nprint('<hi>')\n```")
        self.assertEqual(
            rendered,
            '<pre><code class="language-python">print(&#x27;&lt;hi&gt;&#x27;)</code></pre>',
        )

    def test_a_fence_with_no_language(self):
        self.assertEqual(mdpage.render("```\nplain\n```"), "<pre><code>plain</code></pre>")


class TitleTests(unittest.TestCase):
    def test_the_first_h1_is_the_title(self):
        self.assertEqual(mdpage.title_of("# Real title\n\nbody"), "Real title")

    def test_the_file_name_is_the_fallback(self):
        self.assertEqual(mdpage.title_of("no heading here", "notes"), "notes")

    def test_a_second_level_heading_is_not_the_title(self):
        self.assertEqual(mdpage.title_of("## Sub\n\n# Real"), "Real")


class PageTests(unittest.TestCase):
    def test_the_page_has_a_doctype_a_title_and_the_body(self):
        document = mdpage.page("My page", "<p>hi</p>")
        self.assertTrue(document.startswith("<!doctype html>"))
        self.assertIn("<title>My page</title>", document)
        self.assertIn("<p>hi</p>", document)

    def test_a_title_with_markup_is_escaped(self):
        self.assertIn("<title>A &amp; B</title>", mdpage.page("A & B", ""))


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def test_every_markdown_file_becomes_a_page(self):
        (self.root / "notes").mkdir()
        (self.root / "notes" / "one.md").write_text("# One\n\nbody", encoding="utf-8")
        (self.root / "notes" / "two.md").write_text("no heading", encoding="utf-8")
        written = mdpage.build(self.root / "notes", self.root / "site")
        self.assertEqual([p.name for p in written], ["one.html", "two.html"])
        html_text = (self.root / "site" / "one.html").read_text(encoding="utf-8")
        self.assertIn("<h1>One</h1>", html_text)
        self.assertIn("<title>One</title>", html_text)

    def test_a_missing_folder_is_refused(self):
        with self.assertRaises(NotADirectoryError):
            mdpage.build(self.root / "nope", self.root / "site")

    def test_an_empty_folder_writes_nothing(self):
        (self.root / "empty").mkdir()
        self.assertEqual(mdpage.build(self.root / "empty", self.root / "site"), [])


if __name__ == "__main__":
    unittest.main()
