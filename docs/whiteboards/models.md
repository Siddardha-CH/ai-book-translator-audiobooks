# Whiteboard: all the models

Last updated 27 December 2026. Sources and details: [VOICE_ENGINES.md](../VOICE_ENGINES.md).

✅ in use · 👍 tried and liked · 🔜 try next · 💤 maybe later · ❌ passed over

Each box says why the model is worth knowing. The note on its line is what it needs, or why
it was passed over. The number is the
[public listening score](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice)
(higher is better). The reasons come from the makers' pages and the scores. Only Kokoro, Phonon
and the lighter Hy-MT3 models have been run here.

The dashed boxes are the licences:

- **Open:** a free licence (Apache 2.0 or MIT) that allows any use.
- **Personal only:** research and non-commercial use.
- **Restricted:** the maker's own terms, with limits on commercial use. Read them first.
- **NVIDIA's own:** commercial use is allowed, on NVIDIA's terms.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 26, "rankSpacing": 45, "padding": 10, "curve": "stepBefore", "wrappingWidth": 400}}}%%
flowchart LR
    M([Models]) -->|reads aloud| V([Voice])
    M -->|into English| T([Translation])

    V -->|calm, even| S([Steady])
    V -->|expressive| F([Feeling])
    V -->|from a recording| C([Copying])
    V -->|everything else| O([Other])

    T -->|used here| H([Hy-MT3])
    T -->|in ebook2audiobook| A([Argos])

    S --> Sopen{{"Open"}}
    Sopen -->|Mac| kokoro["✅ Kokoro 82M · 1060<br/>Steady and light, with many voices"]
    Sopen -->|Mac, English only| phonon["👍 Phonon 31M · 1105<br/>Scores higher and runs faster than Kokoro"]

    S --> Snvidia{{"NVIDIA's own"}}
    Snvidia -->|no gain over Kokoro| magpie["❌ Magpie 357M · 1060<br/>Misread many numbers in a rival's test"]

    F --> Fopen{{"Open"}}
    Fopen -->|graphics card| zonos["🔜 ZONOS3-Mini · no score<br/>Emotion can be set word by word"]
    Fopen -->|scored size unknown| ming["💤 Ming-3.0 · 1175<br/>Best score of the fully open voices"]
    Fopen -->|graphics card| orpheus["💤 Orpheus 3B · no score<br/>Can laugh, sigh and gasp on cue"]
    Fopen -->|graphics card| maya["💤 Maya1 · 1048<br/>Describe the voice you want, add emotions in the text"]

    F --> Fpersonal{{"Personal only"}}
    Fpersonal -->|graphics card| breeze["🔜 Breeze TTS 2 · 1234<br/>You describe the delivery in plain words"]

    F --> Frestricted{{"Restricted"}}
    Frestricted -->|too large| fish3["❌ Fish Audio Drama 3 · 1281<br/>Best downloadable score, made for drama"]

    C --> Copen{{"Open"}}
    Copen -->|small, 0.5B| chatterbox["💤 Chatterbox · 1021<br/>Copies a voice and lets you turn emotion up or down"]
    Copen -->|8 GB card| voxcpm["💤 VoxCPM2 · no score<br/>Many languages, free for commercial use"]

    C --> Crestricted{{"Restricted"}}
    Crestricted -->|low score| xtts["❌ XTTS v2 · 915<br/>Well known, but from 2023 and since overtaken"]

    O --> Oopen{{"Open"}}
    Oopen -->|graphics card| firered["💤 FireRedTTS3 · no score<br/>Has a version that follows instructions"]
    Oopen -->|low score| vibe["❌ VibeVoice 1.5B · 957<br/>Up to 90 minutes in one go, four speakers"]

    O --> Opersonal{{"Personal only"}}
    Opersonal -->|graphics card| fish2["💤 Fish Audio S2 Pro · 1101<br/>Scores above Kokoro"]
    Opersonal -->|graphics card| voxtral["💤 Voxtral TTS · 1095<br/>Scores above Kokoro, nine languages"]

    O --> Orestricted{{"Restricted"}}
    Orestricted -->|low score| higgs["❌ Higgs Audio V3 · 1031<br/>Its licence does allow making audiobooks"]

    H --> Hopen{{"Open"}}
    Hopen -->|Mac, or card under 7.5 GB| hy18["✅ 1.8B<br/>Light enough for 8 GB of memory"]
    Hopen -->|card with 7.5 GB or more| hy7["✅ 7B<br/>Larger, so it should read better"]
    Hopen -->|card with 11 GB or more| hy7q["✅ 7B Q8<br/>The same 7B, less compressed"]
    Hopen -->|card with 22 GB or more| hy30["✅ 30B · never run yet<br/>The largest, so it should be the best"]

    A --> Aopen{{"Open"}}
    Aopen -->|not compared with ours| argos["💤 Argos Translate<br/>Small and light; many languages in one run"]
    classDef use fill:#d3f2dd,stroke:#1f7a42,color:#0d2b18
    classDef liked fill:#d5e8fb,stroke:#2563a8,color:#0c2238
    classDef next fill:#ffe9b8,stroke:#b07a00,color:#332300
    classDef maybe fill:#eeeeee,stroke:#888888,color:#222222
    classDef no fill:#fbdcdc,stroke:#b04545,color:#3a1010
    classDef licence fill:#ffffff,stroke:#555555,color:#222222,stroke-dasharray:4 3
    class Sopen,Fopen,Copen,Oopen,Hopen,Aopen,Fpersonal,Opersonal,Frestricted,Crestricted,Orestricted,Snvidia licence
    class kokoro,hy18,hy7,hy7q,hy30 use
    class phonon liked
    class breeze,zonos next
    class ming,orpheus,maya,chatterbox,voxcpm,firered,fish2,voxtral,argos maybe
    class magpie,fish3,xtts,higgs,vibe no
```

**To update it:** change the mark at the start of the model's box, and its name in the
`class` lines at the bottom, which set the colour.
