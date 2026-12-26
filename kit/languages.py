"""The languages Hy-MT3 translates, from its model card, and telling English apart."""

from __future__ import annotations

import re

_LISTED = """
Afrikaans af|Albanian sq|Amharic am|Arabic ar|Armenian hy|Assamese as|Azerbaijani az|Bashkir ba|
Basque eu|Belarusian be|Bengali bn|Bulgarian bg|Burmese my|Cantonese yue|Catalan ca|Cebuano ceb|
Central Kurdish ckb|Chinese zh|Croatian hr|Czech cs|Danish da|Dutch nl|English en|Esperanto eo|
Estonian et|Filipino tl|Finnish fi|French fr|Galician gl|Georgian ka|German de|Greek el|Gujarati gu|
Haitian Creole ht|Hebrew he|Hindi hi|Hungarian hu|Icelandic is|Indonesian id|Irish ga|Italian it|
Japanese ja|Javanese jv|Kannada kn|Arabic Kazakh kk-Arab|Cyrillic Kazakh kk|Khmer km|Korean ko|
Kurdish ku|Kyrgyz ky|Lao lo|Latvian lv|Lithuanian lt|Luxembourgish lb|Macedonian mk|Malagasy mg|
Malay ms|Malayalam ml|Maltese mt|Marathi mr|Cyrillic Mongolian mn|Traditional Mongolian mn-Mong|
Nepali ne|Norwegian nb|Norwegian Nynorsk nn|Odia or|Pashto ps|Persian fa|Polish pl|Portuguese pt|
Punjabi pa|Romanian ro|Russian ru|Sanskrit sa|Scottish Gaelic gd|Serbian sr|Sindhi sd|Sinhala si|
Slovak sk|Slovenian sl|Somali so|Spanish es|Sundanese su|Swahili sw|Swedish sv|Tajik tg|Tamil ta|
Tatar tt|Telugu te|Thai th|Tibetan bo|Traditional Chinese zh-Hant|Turkish tr|Turkmen tk|Ukrainian uk|
Urdu ur|Uyghur ug|Uzbek uz|Vietnamese vi|Waray war|Welsh cy|Yiddish yi"""
LANGUAGES = dict(entry.strip().rsplit(" ", 1) for entry in _LISTED.split("|"))  # name -> code

# Written with other letters than ours, so foreign letters in a result prove nothing.
OTHER_SCRIPTS = set("am ar hy as ba be bn bg my yue ckb zh ka el gu he hi ja kn kk-Arab kk km ko ky lo "
                    "mk ml mr mn mn-Mong ne or ps fa pa ru sa sr sd si tg ta tt te th bo zh-Hant uk ur "
                    "ug yi".split())
RIGHT_TO_LEFT = {"ar", "ckb", "fa", "he", "kk-Arab", "ps", "sd", "ug", "ur", "yi"}


def find(name: str) -> str:
    """The model's name for a language given by name or code."""
    wanted = name.strip().lower()
    for language, code in LANGUAGES.items():
        if wanted in (language.lower(), code.lower()):
            return language
    raise ValueError(f"{name!r} is not one of the {len(LANGUAGES)} languages; "
                     "see them with: translate.py --languages")


def is_english(text: str) -> bool | None:
    """None when there is too little text to tell."""
    words = re.findall(r"[^\W\d_]+", text[:400_000].lower())
    if len(words) < 100 and len(text) < 600:
        return None
    # About 13% of English prose; almost none of any other language.
    common = sum(word in {"the", "and", "of", "that", "with"} for word in words)
    return common > 0.05 * len(words)
