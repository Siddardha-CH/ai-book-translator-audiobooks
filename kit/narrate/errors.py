"""Exception types raised by :mod:`narrate`."""

from __future__ import annotations


class NarrateError(Exception):
    """Base class for every error this package raises deliberately."""


class ModelNotFoundError(NarrateError):
    """A required model file is missing from the cache."""


class DownloadError(NarrateError):
    """A model file could not be downloaded or failed its integrity check."""


class FFmpegNotFoundError(NarrateError):
    """ffmpeg is needed for the requested output format but was not found."""


class EncodingError(NarrateError):
    """ffmpeg ran but returned a failure."""


class EmptyDocumentError(NarrateError):
    """The Markdown input contained nothing that could be spoken."""
