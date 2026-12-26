# Contributing

Thank you for helping.

## Most useful right now

- Try `setup.bat` on Windows or `setup.sh` on Linux and say how it went.
- Run a full-length book from start to finish.
- Try the 30B model.
- Report a book that comes out wrong.

## Reporting a problem

Open an issue with your system, the command, and what it printed. Please **do not attach
books that are under copyright**; a few lines that show the problem, or a link to a
public-domain book, are enough. What a command prints can contain your user name in
folder paths: look before you paste.

## Changing the code

```bash
./setup.sh
.venv/bin/python -m kit.tests    # seconds; downloads and loads no models
```

- Run the tests, then make one short book from start to finish.
- For a bug, add a case to `kit/tests.py` that fails without your fix.
- Keep it to two main scripts, `translate.py` and `audiobook.py`. The rest is internal.
- It must keep working on Mac, Windows and Linux: use `pathlib`, and pass
  `encoding="utf-8"` when reading or writing text.
- Everything the kit downloads or makes stays inside its own folder.
- A new dependency goes into `requirements.txt` and `THIRD_PARTY.md`, and its licence
  must be compatible with GPL-3.0. A new download needs a SHA-256 checksum.
- Help with getting round DRM is not accepted.

[CLAUDE.md](CLAUDE.md) explains the code and the traps already hit. It is written for
coding assistants, but reads well for people too.

By contributing you agree that your work is under the [MIT licence](LICENSE).
