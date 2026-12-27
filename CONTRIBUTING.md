# Contributing

Thank you for helping.

## Most useful right now

- Try `setup.bat` on Windows and say how it went. Linux other than Ubuntu 22.04 helps too.
- Run a full-length book from start to finish.
- Try the 30B model.
- Audition an [open source voice](docs/whiteboards/models.md) on a page of a book and
  [say how it sounded](https://github.com/rohitdavas/ai-book-translator-audiobooks/issues/new?template=voice-audition.yml).
- Read another language? [Show us a passage](https://github.com/rohitdavas/ai-book-translator-audiobooks/issues/new?template=translation.yml)
  that was translated badly.
- Report a book that comes out wrong.

[ROADMAP.md](ROADMAP.md) says what comes next.

## Questions and ideas

Ask in [Discussions](https://github.com/rohitdavas/ai-book-translator-audiobooks/discussions).
Issues are for faults, test results and jobs to be done.

## Reporting a problem

[Open an issue](https://github.com/rohitdavas/ai-book-translator-audiobooks/issues/new/choose)
and pick the form that fits. Please **do not attach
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

[docs/EXTENDING.md](docs/EXTENDING.md) has recipes for the usual additions.
[AGENTS.md](AGENTS.md) explains the code and the traps already hit; it is written for AI
agents, but reads well for people too.

## Using an AI agent

Welcome, and expected: this project is AI first. The same standard holds for all code:

- You have read the change and can explain it. You are its author, not the agent.
- You ran the tests and made a short book yourself, and listened to it.
- Say in the pull request that an agent helped, and what you did not test.
- One change per pull request. Large unasked-for rewrites will be turned down.

By contributing you agree that your work is under the [MIT licence](LICENSE).
