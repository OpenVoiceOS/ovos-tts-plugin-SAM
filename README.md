# ovos-tts-plugin-SAM
<!-- agent-hint
covers: what the plugin does, install, configuration, one Python example and the page table
source: ovos_tts_plugin_SAM/__init__.py, pyproject.toml, .github/workflows/build-tests.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin gives the assistant the voice of S.A.M. (Software Automatic Mouth). S.A.M. is a retro speech synthesizer. The plugin speaks English only, and it uses no voice model and no cloud service.

The plugin runs the `sam` program from [vidarh/SAM](https://github.com/vidarh/SAM). That program is a C version of the SAM speech software for the Commodore 64.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-SAM
```

Use `--prerelease=allow`, because the releases that behave as these pages describe are prereleases. Run the command in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

The package holds no `sam` program. When the system has none, the plugin builds it at the first synthesis. The build needs network access, `git`, `make`, `gcc` and the SDL 1.2 development files. On Debian:

```bash
sudo apt-get install build-essential git libsdl1.2-dev
```

[The sam program](docs/binary.md) tells you how the plugin finds or builds it.

## Configuration

Put this block in `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-SAM",
    "ovos-tts-plugin-SAM": {}
  }
}
```

These keys go in the `ovos-tts-plugin-SAM` block:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `voice` | unset, which gives the values of the `SAM` preset | The [voice preset](docs/voices.md). |
| `binary` | unset | The full path of the `sam` program. |
| `lang` | the `lang` of the `tts` block, else the `lang` of the whole configuration | The language tag. It must name English. |
| `enable_cache` | `true` | Keeps the synthesized audio and uses it again. See [Python use](docs/python.md#cache). |
| `sentence_tokenize` | unset | `true` splits an utterance into sentences and synthesizes each one. |

The `sam` program cuts long input with no error. It can stop after about 120 phoneme characters, and it reads at most 255 characters of text. Set `sentence_tokenize` to `true`, so that a long answer goes to the program one sentence at a time. A single long sentence can still lose its end. See [issue #47](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM/issues/47).

## Example

```python
from ovos_tts_plugin_SAM import SAMTTS
tts = SAMTTS(config={"lang": "en-US", "voice": "elf"})
wav_file, phonemes = tts.get_tts("Hello world", "hello.wav")
print(wav_file)  # hello.wav
print(phonemes)  # None
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voices](docs/voices.md) | The six presets, their values and the language limit. |
| [The sam program](docs/binary.md) | How the plugin finds or builds the program that speaks. |
| [Python use](docs/python.md) | The class, the call arguments, the errors, the cache and the entry points. |
| [Docker](docs/docker.md) | A container that serves this voice over HTTP. |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-plugins-reference/) | The reference of the OpenVoiceOS TTS plugins. |

## Related projects

- [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) serves a TTS plugin over HTTP. The Docker image uses it.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) loads and configures TTS plugins.

## Credits

Don't Ask Software, which became SoftVoice, Inc., published SAM in 1982. [vidarh/SAM](https://github.com/vidarh/SAM) is the C version that this plugin runs.

The [original manual (archived copy)](https://web.archive.org/web/20161105151938/http://www.retrobits.net/atari/sam.shtml) and the [manual of the equivalent Apple II program](http://www.apple-iigs.info/newdoc/sam.pdf) describe the speech software.

## License

The software is a [reverse-engineered version](https://github.com/vidarh/SAM) of a commercial program. The copyright holder is SoftVoice, Inc. (www.text2speech.com).

Attempts to contact the company failed. The status of the original software is therefore best described as [Abandonware](http://en.wikipedia.org/wiki/Abandonware).

As long as this is the case, the code cannot carry a specific open source software license. Use it at your own risk.

The package metadata in `pyproject.toml` declares `Apache-2.0`. The repository holds no license file.
