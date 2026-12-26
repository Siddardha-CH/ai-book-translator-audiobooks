"""Allow ``python -m narrate``.

The guard matters on Windows and macOS, where multiprocessing uses ``spawn``
and re-imports this module in every worker.
"""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
