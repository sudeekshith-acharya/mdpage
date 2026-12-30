"""Turn a folder of Markdown files into a small static site, with the standard library only.

The subset is deliberate: headings, paragraphs, lists, quotes, fenced code,
rules, and inline code, bold, italic and links. Anything else is left as text
rather than half-rendered, and the README says so.
"""

import argparse
import html
import re
import sys
from pathlib import Path

INLINE_CODE = re.compile(r"`([^`]+)`")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
RULE = re.compile(r"^\s*(-{3,}|\*{3,})\s*$")
BULLET = re.compile(r"^\s*[-*]\s+(.*)$")
NUMBERED = re.compile(r"^\s*\d+\.\s+(.*)$")

STYLE = """
:root { color-scheme: light dark; }
body { max-width: 42rem; margin: 0 auto; padding: 3rem 1.25rem 5rem;
       font: 17px/1.65 Georgia, "Times New Roman", serif; color: #1b1b1b; background: #fdfcf9; }
h1, h2, h3 { line-height: 1.2; font-family: system-ui, sans-serif; }
h1 { font-size: 2rem; margin-bottom: 0.2rem; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.9em;
       background: #f0ede6; padding: 0.1em 0.35em; border-radius: 4px; }
pre { background: #f0ede6; padding: 1rem; border-radius: 8px; overflow-x: auto; }
pre code { background: none; padding: 0; }
blockquote { margin: 1.5rem 0; padding-left: 1rem; border-left: 3px solid #d8d2c4; color: #4a4a4a; }
hr { border: 0; border-top: 1px solid #d8d2c4; margin: 2rem 0; }
a { color: #8a3b12; }
@media (prefers-color-scheme: dark) {
  body { color: #e8e4dc; background: #17161a; }
  code, pre { background: #232228; }
  blockquote { border-color: #3a3944; color: #b9b4aa; }
  a { color: #f0a37a; }
}
"""


def inline(text):
    """Escape the text, then apply the inline rules, leaving code spans alone."""
    stash = {}

    def keep(match):
        key = f"\x00{len(stash)}\x00"
        stash[key] = f"<code>{html.escape(match.group(1))}</code>"
        return key

    text = INLINE_CODE.sub(keep, text)

    def keep_link(match):
        key = f"\x00{len(stash)}\x00"
        href = html.escape(match.group(2), quote=True)
        label = html.escape(match.group(1), quote=False)
        stash[key] = f'<a href="{href}">{label}</a>'
        return key

    text = LINK.sub(keep_link, text)
    text = html.escape(text, quote=False)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)
    for key, code in stash.items():
        text = text.replace(key, code)
    return text


def starts_block(line):
    return bool(
        line.startswith("```")
        or HEADING.match(line)
        or RULE.match(line)
        or line.lstrip().startswith(">")
        or BULLET.match(line)
        or NUMBERED.match(line)
    )


def render(markdown):
    """Markdown in, HTML body out."""
    lines = markdown.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        if line.startswith("```"):
            language = line[3:].strip()
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            attribute = f' class="language-{html.escape(language, quote=True)}"' if language else ""
            out.append(f"<pre><code{attribute}>{html.escape(chr(10).join(code))}</code></pre>")
            continue

        heading = HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2).strip())}</h{level}>")
            i += 1
            continue

        if RULE.match(line):
            out.append("<hr>")
            i += 1
            continue

        if line.lstrip().startswith(">"):
            quote = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                quote.append(lines[i].lstrip()[1:].strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(quote))}</p></blockquote>")
            continue

        for pattern, tag in ((BULLET, "ul"), (NUMBERED, "ol")):
            if pattern.match(line):
                items = []
                while i < len(lines) and pattern.match(lines[i]):
                    items.append(inline(pattern.match(lines[i]).group(1).strip()))
                    i += 1
                out.append(f"<{tag}>" + "".join(f"<li>{item}</li>" for item in items) + f"</{tag}>")
                break
        else:
            paragraph = [line.strip()]
            i += 1
            while i < len(lines) and lines[i].strip() and not starts_block(lines[i]):
                paragraph.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(paragraph))}</p>")

    return "\n".join(out)


def title_of(markdown, fallback="Untitled"):
    for line in markdown.replace("\r\n", "\n").split("\n"):
        heading = HEADING.match(line)
        if heading and len(heading.group(1)) == 1:
            return re.sub(r"[`*]", "", heading.group(2)).strip() or fallback
    return fallback


def page(title, body):
    return (
        "<!doctype html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n"
        f"{body}\n</body>\n</html>\n"
    )


def build(source_dir, output_dir):
    """Convert every .md in source_dir to .html in output_dir. Returns the files written."""
    source = Path(source_dir)
    if not source.is_dir():
        raise NotADirectoryError(f"{source_dir} is not a folder")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    written = []
    for path in sorted(source.glob("*.md")):
        markdown = path.read_text(encoding="utf-8")
        target = output / (path.stem + ".html")
        target.write_text(page(title_of(markdown, path.stem), render(markdown)), encoding="utf-8")
        written.append(target)
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description="Turn Markdown into a small static site.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build", help="convert a folder of .md files")
    build_parser.add_argument("source")
    build_parser.add_argument("output")

    render_parser = subparsers.add_parser("render", help="print one file as HTML on stdout")
    render_parser.add_argument("file")

    args = parser.parse_args(argv)
    if args.command == "build":
        try:
            written = build(args.source, args.output)
        except NotADirectoryError as error:
            print(error, file=sys.stderr)
            return 1
        for path in written:
            print(f"wrote {path}")
        if not written:
            print("no .md files found", file=sys.stderr)
        return 0

    text = Path(args.file).read_text(encoding="utf-8")
    sys.stdout.write(page(title_of(text, Path(args.file).stem), render(text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
