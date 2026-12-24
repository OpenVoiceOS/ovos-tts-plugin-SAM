# Python use
<!-- agent-hint
covers: the SAMTTS class, get_tts, the plugin factory, errors, cache, entry points
source: ovos_tts_plugin_SAM/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/voices.md, docs/binary.md
-->

This page is for a program that calls the plugin directly. An OpenVoiceOS system needs only the configuration in the [README](../README.md#configuration).

## Load through the plugin manager

```python
from ovos_plugin_manager.tts import OVOSTTSFactory

tts = OVOSTTSFactory.create({
    "module": "ovos-tts-plugin-SAM",
    "lang": "en-US",
    "ovos-tts-plugin-SAM": {"voice": "stuffy guy"},
})
tts.get_tts("Good morning", "morning.wav")
```

The factory checks the language when it loads the plugin. A language that is not English raises `ValueError` with the text `SAMTTS only supports english`.

## Call arguments

`SAMTTS.get_tts` has this signature:

```python
get_tts(self, sentence, wav_file, lang=None, voice=None, pitch=None, speed=None, mouth=None, throat=None)
```

- `sentence` is the text to speak.
- `wav_file` is the path of the WAV file to write.
- `lang` is optional. A value that does not name English raises `ValueError` with the text `only english is supported`.
- `voice` is a [preset name](voices.md#presets).
- `pitch`, `speed`, `mouth` and `throat` are [your own values](voices.md#your-own-values).

`get_tts` does not split `sentence`. The `sam` program reads at most 255 characters of it, and it can stop earlier in a long sentence, with no error. Give it short sentences. See [issue #47](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM/issues/47).

The call returns `(wav_file, None)`. The plugin makes no phonemes, so a device gets no mouth movements from this voice.

The call does not check the exit status of `sam`. Check that the file exists when you need to know that the synthesis worked.

## Languages

`SAMTTS.available_languages` is `{"en"}`. The function `is_english(lang)` of the module gives the answer that both checks use.

## Cache

`synth` and `execute` come from the TTS base class of the plugin manager. They keep the audio of each sentence. The cache separates entries by sentence, voice and language.

`pitch`, `speed`, `mouth` and `throat` are not part of that separation. So a second `synth` call with other numbers returns the first audio. Set `enable_cache` to `false` when you change these numbers between calls. `get_tts` does not use the cache.

## Entry points

`pyproject.toml` registers these entry points:

| Group | Name | Object |
| :--- | :--- | :--- |
| `opm.tts` | `ovos-tts-plugin-SAM` | `ovos_tts_plugin_SAM:SAMTTS` |
| `opm.tts.config` | `ovos-tts-plugin-SAM.config` | `ovos_tts_plugin_SAM:SAMTTSPluginConfig` |

`SAMTTSPluginConfig` lists the six presets under `en`. Each entry holds the voice name and metadata: the display name, the gender, the offline mark and a priority number.

---

[← Prev](binary.md) · [Home](index.md) · [Next →](docker.md)
