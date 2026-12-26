"""narrate -- turn Markdown into a narrated audiobook with a local TTS model.

The short version::

    from narrate import speak_markdown

    speak_markdown("book.md", "book.mp3")

The longer version, when you want control::

    from narrate import Narrator, Settings

    settings = Settings(voice="bf_emma", speed=1.05, output_format="m4b")
    narrator = Narrator(settings)
    result = narrator.render_file("book.md", "book.m4b")
    print(result.summary())

Nothing leaves your machine: the model runs locally and is cached after the
first download.
"""

from __future__ import annotations

__version__ = "0.1.0"

from .audio import ChapterMark
from .chunking import chunk_text, split_sentences
from .config import Loudness, Pauses, Settings, cache_dir
from .document import Block, Chapter, Document, build_document, load_document
from .engine import KokoroEngine, SpeechEngine, available_voices
from .errors import (
    DownloadError,
    EmptyDocumentError,
    EncodingError,
    FFmpegNotFoundError,
    ModelNotFoundError,
    NarrateError,
)
from .lexicon import Lexicon, build_lexicon, default_lexicon
from .models import ensure_models, model_paths
from .pipeline import Narrator, Progress, RenderResult, speak_markdown
from .speech_text import speakable

__all__ = [
    "__version__",
    # the simple way in
    "speak_markdown",
    "Narrator",
    "Settings",
    # configuration
    "Pauses",
    "Loudness",
    "cache_dir",
    # documents
    "Document",
    "Chapter",
    "Block",
    "build_document",
    "load_document",
    # text
    "speakable",
    "chunk_text",
    "split_sentences",
    "Lexicon",
    "build_lexicon",
    "default_lexicon",
    # engine and models
    "KokoroEngine",
    "SpeechEngine",
    "available_voices",
    "ensure_models",
    "model_paths",
    # results
    "RenderResult",
    "Progress",
    "ChapterMark",
    # errors
    "NarrateError",
    "ModelNotFoundError",
    "DownloadError",
    "FFmpegNotFoundError",
    "EncodingError",
    "EmptyDocumentError",
]
