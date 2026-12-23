# Voices
<!-- agent-hint
covers: voice presets, voice selection, numeric voice values, language support
source: ovos_tts_plugin_SAM/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md, docs/docker.md
-->

This page lists the voice presets and tells you how to select one. A preset is a set of four numbers that the plugin gives to the `sam` program.

## Presets

| Voice | Pitch | Speed | Mouth | Throat | Gender in the metadata |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `SAM` | 64 | 72 | 128 | 128 | male |
| `elf` | 64 | 72 | 160 | 110 | neutral |
| `little robot` | 60 | 92 | 190 | 190 | neutral |
| `stuffy guy` | 72 | 82 | 105 | 110 | male |
| `little old lady` | 32 | 82 | 145 | 145 | female |
| `extra-terrestrial` | 64 | 100 | 200 | 150 | neutral |

The values are those that the [original manual](http://www.retrobits.net/atari/sam.shtml) lists as typical.

The plugin compares the voice name without regard to letter case. A name that is not in the table gives the values of `SAM`, with no error.

## Select a voice

Set `voice` in the configuration:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-SAM",
    "ovos-tts-plugin-SAM": {
      "voice": "stuffy guy"
    }
  }
}
```

From Python, call `set_voice`, or give `voice` to one `get_tts` call:

```python
from ovos_tts_plugin_SAM import SAMTTS

tts = SAMTTS(config={"lang": "en-US"})
tts.set_voice("little robot")
tts.get_tts("I am a robot", "robot.wav")
tts.get_tts("I am an elf", "elf.wav", voice="elf")
```

## Your own values

The configuration has no key for the four numbers. Give `pitch`, `speed`, `mouth` or `throat` to a `get_tts` call:

```python
from ovos_tts_plugin_SAM import SAMTTS

tts = SAMTTS(config={"lang": "en-US"})
tts.get_tts("Hello", "low.wav", pitch=96, speed=90)
```

A number that you give replaces that number of the voice. A value of `0` counts as not given.

## Language

The plugin speaks English only. A tag names English when its first part is `en` or `eng`. The first part ends at the first `-` or `_`. Letter case and space around that part have no effect. So `en`, `en-US`, `en_GB` and `eng` are English, and `english` is not.

The plugin refuses every other language. It does not support pt-PT, pt-BR, es-CO, fr-FR, it-IT, de-DE, nl-NL, da-DK, kab, hi-IN, bn-IN or mwr.

---

[Home](index.md) · [Next →](binary.md)
