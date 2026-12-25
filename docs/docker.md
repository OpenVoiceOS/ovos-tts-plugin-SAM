# Docker
<!-- agent-hint
covers: the container image, the build argument, the compose file and the HTTP addresses
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/voices.md, docs/binary.md
-->

This page tells you how to serve the S.A.M. voice over HTTP from a container. The image runs [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) with this plugin on port `9666`. The image holds the `sam` program, and the plugin needs no model and no cloud service.

## Run the published image

```bash
docker run -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-sam:dev
```

## Build the image

```bash
docker build -t ovos-tts-plugin-sam .
docker run -p 9666:9666 ovos-tts-plugin-sam
```

The default voice is `SAM`. The build argument `SAM_VOICE` selects a different [preset](voices.md#presets):

```bash
docker build --build-arg SAM_VOICE="stuffy guy" -t ovos-tts-plugin-sam .
```

## Docker Compose

`docker-compose.yml` names the `latest` tag, and the registry holds no image with that tag. Change the tag in that file to `dev`, or replace the `image` line with `build: .`. Then run:

```bash
docker compose up
```

The compose file restarts the container unless you stop it. Its health check reads `/status`.

## HTTP addresses

| Request | Result |
| :--- | :--- |
| `GET http://localhost:9666/synthesize/hello` | Audio of the word "hello". |
| `GET http://localhost:9666/v2/synthesize?utterance=hello&voice=elf` | Audio with the `elf` preset. |
| `GET http://localhost:9666/status` | The plugin name, the languages and the configured voice. |

The server also has routes that accept the requests of other TTS APIs, such as ElevenLabs. The [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) documentation lists them.

The server uses the [cache](python.md#cache) of the plugin manager. A second request for one sentence with other `pitch` or `speed` values returns the first audio.

The server gives the whole text of an HTTP request to the `sam` program, which cuts long input with no error. The `sentence_tokenize` key has no effect here. Send one short sentence in each request. See [issue #47](https://github.com/OpenVoiceOS/ovos-tts-plugin-SAM/issues/47).

---

[← Prev](python.md) · [Home](index.md)
