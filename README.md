# mdpage

A small static site generator: give it a folder of Markdown files, it writes the same pages as plain HTML. Python standard library only, so there is nothing to install and nothing to keep up to date.

![tests](https://img.shields.io/github/actions/workflow/status/sudeekshith-acharya/mdpage/tests.yml?branch=main&label=tests)

I wrote it because a personal site does not need a framework and a build pipeline. It needs a heading, a paragraph, a list and a link, and that is a hundred lines of Python if you are willing to leave the rest out.

## Use it

```sh
python3 mdpage.py build example site
# wrote site/about.html
# wrote site/notes.html
```

Open `site/notes.html` in a browser. To look at one file without writing anything:

```sh
python3 mdpage.py render example/notes.md
```

## What it understands

| Markdown | Becomes |
|---|---|
| `# Heading` to `###### Heading` | `<h1>` to `<h6>` |
| a blank line between blocks | separate paragraphs |
| `- item` or `* item` | an unordered list |
| `1. item` | an ordered list |
| `> words` | a blockquote |
| `---` | a horizontal rule |
| ` ```lang ` … ` ``` ` | a `<pre><code class="language-lang">` block |
| `` `code` `` | inline `<code>`, and the other rules leave it alone |
| `**bold**` and `*italic*` | `<strong>` and `<em>` |
| `[text](url)` | a link |

Every other character is escaped, so a page that talks about `<script>` shows the tags instead of running them. The page template is a single function with a little CSS and a dark mode, and it is the only place styling lives.

## What it does not understand

- No tables, no nested lists, no images, no footnotes, no raw HTML passthrough.
- No front matter or templates. The first `#` heading is the title, the file name is the fallback.
- Links are not checked. That is what [link-check](https://github.com/sudeekshith-acharya/link-check) is for.

Saying no to those is what keeps the code small enough to read in one sitting. If you need them, use a real generator.

## Tests

23 tests, nothing to install, and they run on every push in GitHub Actions:

```sh
python3 -m unittest discover -v
```

They cover the inline rules (including that a code span is not re-formatted, and that a quote in a link address is escaped), every block type, title picking, the page template, and the folder build including a missing folder and an empty one.

## Files

| File | What it is |
|---|---|
| `mdpage.py` | The parser, the page template, the folder build and the command line |
| `test_mdpage.py` | The 23 tests |
| `example/` | Two Markdown files to try it on |
| `.github/workflows/tests.yml` | Runs the tests on every push |

MIT licence.
