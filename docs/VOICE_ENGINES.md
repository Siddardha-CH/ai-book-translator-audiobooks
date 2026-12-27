# Voice engines worth knowing

Checked 26 December 2026. This kit uses Kokoro. The question here is which engines shipped by
[ebook2audiobook](https://github.com/DrewThomasson/ebook2audiobook) are better, and which of
those are open source. Only Phonon has been
run for this project, on a one-minute passage; the rest are untried.

**Score** is the English listening score on the
[Artificial Analysis board](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice):
people compare two clips without knowing which model made them, and higher is better. The clips
are short, so the score does not show how a voice wears over ten hours. Licences are those
stated on each model's own page.

## Better than Kokoro, and open source

| Engine | Score | Licence | Size | Runs on |
| --- | --- | --- | --- | --- |
| [Phonon 31M](https://huggingface.co/gradium/phonon-31m-en) (English) | 1105 | Apache 2.0 | 65 MB | A laptop, no graphics card |
| *Kokoro 82M, for comparison* | *1060* | *Apache 2.0* | | |

Phonon is the only one. Its makers also report fewer misread words than Kokoro on numbers,
dates and units (1.5% against 3.5%; their own test). Only the 31M English model is open: the
40M models are non-commercial.

On an 8 GB M1 Mac it made speech at 14 to 28 times real time, using the Mac's graphics chip and about
350 MB of memory. Kokoro made the same passage at about 3 times, saving the MP3 included.

[Ming-3.0-tts](https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B) scores higher still (1175,
MIT licence), but was not found in ebook2audiobook's list. The board does not say which size
it tested.

## Better than Kokoro, but not open source

The files can be downloaded, but these licences only allow research and non-commercial use.

| Engine | Score | Licence |
| --- | --- | --- |
| [Breeze TTS 2](https://huggingface.co/BreezeBlue/Breeze-TTS-2) | 1234 | Its own; also covers the audio you make |
| [Fish Audio S2 Pro](https://huggingface.co/fishaudio/s2-pro) | 1101 | Its own |
| [Voxtral TTS](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603) | 1095 | CC BY-NC 4.0 |

## Open source, but not better

| Engine | Score | Licence |
| --- | --- | --- |
| [Maya1](https://huggingface.co/maya-research/maya1) | 1048 | Apache 2.0 |
| [Chatterbox](https://huggingface.co/ResembleAI/chatterbox) | 1021 | MIT |
| [VibeVoice 1.5B](https://huggingface.co/microsoft/VibeVoice-1.5B) | 957 | MIT; its makers advise research use only |

Magpie 357M ties with Kokoro (1060), under NVIDIA's own licence. Higgs Audio V3 (1031) and
XTTS v2 (915) score lower and are not open source. Chatterbox can still be worth using for
copying a voice, which Kokoro cannot do.

## Open source, no score found

All Apache 2.0, and candidates for a machine with an NVIDIA card:
[ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini) (27 voices, up to 10 minutes in one go),
[VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (about 8 GB of card memory),
[Orpheus 3B](https://huggingface.co/canopylabs/orpheus-3b-0.1-ft) and
[FireRedTTS3](https://huggingface.co/FireRedTeam/FireRedTTS3-Instruct-HF).

To try one here, see [Use another voice engine](EXTENDING.md#use-another-voice-engine).
