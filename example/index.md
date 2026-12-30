# Field notes

A page written in Markdown and turned into HTML by `mdpage.py`, with no build
tool and nothing to install.

## What this page is testing

- headings, at three levels
- **bold**, *italic* and `inline code`
- a [link](https://github.com/sudeekshith-acharya/mdpage)
- a numbered list:

1. write the Markdown
2. run the command
3. open the file

> The point is not to replace a real static site generator. The point is that a
> hundred lines of ordinary Python can do the part most pages need.

### Code

```sh
python3 mdpage.py build example site
```

---

Everything above is one small file. Edit it and run the command again.
