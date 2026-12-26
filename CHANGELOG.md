# Changelog

## Unreleased

- Setup works on Linux older than Ubuntu 24.04, such as 22.04: it compiles the translation
  program there. Tried on Ubuntu 22.04 with an NVIDIA RTX 4090 and CUDA 12.4.

## 0.1.0 (2026-12-26)

First public version.

- `translate.py`: ebooks in 102 languages to English (or another language), as EPUB,
  Word or Markdown.
- `audiobook.py`: English ebooks to `.m4b` with chapters and cover, in 54 voices.
- One browser page for both.
- Interrupted work carries on where it stopped.
- Instructions for AI agents (`AGENTS.md`) and a guide to extending the kit.
- Setup for Mac, Windows and Linux. Windows and Linux are not yet tested on real
  machines.
