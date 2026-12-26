# Security

Only the latest version is supported.

Please do not open a public issue for a security problem. Use **Security → Report a
vulnerability** on this repository's GitHub page. If that is not available, open an issue
that only asks for a private way to reach the owner, without details.

## What to know

- The page listens on `127.0.0.1` only, so other computers cannot reach it, and it
  refuses requests from other web sites. It has no password: other people logged in to
  the same computer could use it.
- Books are opened by third-party readers (pandoc, lxml, pypdf, mobi). Take care with
  files from people you do not trust.
- Translation models, llama.cpp, and the ffmpeg and uv that setup fetches are checked
  against fixed SHA-256 checksums. The voice model is only checked for its size, and
  Python packages are not pinned to exact versions.
