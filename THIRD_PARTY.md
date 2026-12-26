# What this kit uses

None of this is in the repository. Setup or the first run downloads it from the places
below. Each keeps its own licence; the licence texts are at the links.

## Models

| What | From | Licence |
| --- | --- | --- |
| Hy-MT3 1.8B, 7B (Q8), 30B-A3B, by Tencent | [1.8B](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF), [7B](https://huggingface.co/tencent/Hy-MT3-7B-GGUF), [30B](https://huggingface.co/tencent/Hy-MT3-30B-A3B-GGUF) | Apache-2.0 |
| Hy-MT3 7B (IQ4_XS), made smaller by Xylolabs | [Xylolabs/Hy-MT3-7B-GGUF](https://huggingface.co/Xylolabs/Hy-MT3-7B-GGUF) | Apache-2.0 |
| Kokoro-82M, by hexgrad | [model card](https://huggingface.co/hexgrad/Kokoro-82M); files from [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) | Apache-2.0 |

Kokoro's authors credit two CC BY recordings in its training data:
[Koniwa](https://github.com/koniwa/koniwa) (CC BY 3.0) and
[SIWIS](https://datashare.ed.ac.uk/handle/10283/2353) (CC BY 4.0).

## Programs

| What | Used for | Licence |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | running the translation model | MIT |
| [ffmpeg](https://ffmpeg.org) | audio files. Mac: installed by you. Windows: [gyan.dev build](https://github.com/GyanD/codexffmpeg). Linux: [BtbN build](https://github.com/BtbN/FFmpeg-Builds) | GPL for these builds |
| [uv](https://github.com/astral-sh/uv) | installing Python on Windows and Linux | Apache-2.0 or MIT |
| NVIDIA CUDA runtime, packed by llama.cpp | NVIDIA cards only | NVIDIA's own terms |

## Python packages

| Package | Used for | Licence |
| --- | --- | --- |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | running the voice | MIT |
| [onnxruntime](https://onnxruntime.ai) | running the voice | MIT |
| [espeakng-loader](https://github.com/thewh1teagle/espeakng-loader), which contains [espeak-ng](https://github.com/espeak-ng/espeak-ng) | pronunciation | MIT; **GPL-3.0** for espeak-ng |
| [phonemizer](https://github.com/bootphon/phonemizer) | pronunciation | **GPL-3.0** |
| [mobi](https://github.com/iscc/mobi), from [KindleUnpack](https://github.com/kevinhendricks/KindleUnpack) | Kindle files | **GPL-3.0** |
| [pypandoc_binary](https://github.com/JessicaTegner/pypandoc), which contains [pandoc](https://pandoc.org) | Word, ODT, RTF, FB2 | MIT; **GPL-2.0 or later** for pandoc |
| [pypdf](https://github.com/py-pdf/pypdf) | PDF | BSD-3-Clause |
| [lxml](https://lxml.de) | EPUB and HTML | BSD-3-Clause |
| [markdownify](https://github.com/matthewwithanm/python-markdownify) | HTML to Markdown | MIT |
| [Markdown](https://github.com/Python-Markdown/markdown) | Markdown to EPUB | BSD-3-Clause |
| [charset-normalizer](https://github.com/jawah/charset_normalizer) | old text encodings | MIT |
| [soundfile](https://github.com/bastibe/python-soundfile) | sound files | BSD-3-Clause |
| [numpy](https://github.com/numpy/numpy) | sound | BSD-3-Clause and others |

These bring a few small packages of their own.

## What the GPL parts mean

This repository's code is MIT, which is compatible with the GPL. You can use, change and
share it freely. If you distribute it **together with** the GPL parts, such as in an
installer or a container image, that whole package has to follow the GPL.
This is a summary, not legal advice.

## Code in this repository

`kit/narrate/` is a changed copy of the `narrate` package,
[MIT](kit/narrate/LICENSE). Changed for books: money, times and roman numerals are read
properly, "in" after a number is no longer read as "inches", work is saved in small parts
so that it can resume, and long books are joined on disk instead of in memory.
