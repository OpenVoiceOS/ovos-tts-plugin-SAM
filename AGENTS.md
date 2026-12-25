# AGENTS.md

This repository is an OpenVoiceOS TTS plugin. It runs the `sam` program of [vidarh/SAM](https://github.com/vidarh/SAM) to speak English with S.A.M. voice presets.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_plugin_SAM/__init__.py` | `is_english`, `SAMTTS`, `SAMTTSValidator`, `SAMTTSPluginConfig`. |
| `ovos_tts_plugin_SAM/version.py` | The version. The release workflows write it. |
| `pyproject.toml` | Metadata, dependencies, the `opm.tts` and `opm.tts.config` entry points. |
| `Dockerfile`, `docker-compose.yml` | `ovos-tts-server` with this plugin on port 9666. |
| `test/` | Unit tests. `test/end2end/` holds the intelligibility test. |
| `docs/` | User pages and `check_examples.py`. |
| `.github/workflows/` | CI, mostly reusable workflows of `OpenVoiceOS/gh-automations`. |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
```

A real synthesis needs a `sam` program. `docs/binary.md` lists the build requirements.

## Test and lint

Unit tests, as in `.github/workflows/build-tests.yml`:

```bash
.venv/bin/pytest test --ignore=test/end2end
```

`test/test_tts.py` synthesizes audio, so it builds `sam` when the host has none. The build needs network access. In any other unit test, do not run the real build. Replace `compile_and_install_software`, as `test/test_imports.py` does.

Intelligibility, as in `.github/workflows/tts-intelligibility.yml`. The workflow reports the score and does not fail on it.

```bash
TTS_MAX_WER=0.5 .venv/bin/pytest test/end2end/test_tts_intelligibility.py -v -s
```

Lint, as in `.github/workflows/lint.yml`:

```bash
ruff check . --exclude _gh_automations
```

Docs check:

```bash
python3 docs/check_examples.py
```

`.github/workflows/opm-check.yml` checks the plugin entry points.

## Rules that the tests enforce

- `__init__` does not build or look for `sam`, which waits for the first synthesis (`test/test_lazy_binary.py`).
- The validator and `get_tts` use `is_english`, and give the same answer for a tag (`test/test_lang_predicate.py`).
- An unsupported language raises `ValueError` (`test/test_validator.py`).
- `get_tts` with no language synthesizes (`test/test_lang_predicate.py`).
- The module does not import `distutils` (`test/test_imports.py`).

## Release

Do not edit `version.py`. A pull request that is merged to `dev` publishes an alpha (`.github/workflows/release_workflow.yml`). A merge that changes only documentation makes no alpha. Documentation is a Markdown file in the root, or a Markdown page or image in `docs/`. `CHANGELOG.md` is not documentation. A pull request of `allcontributors[bot]` or `pre-commit-ci[bot]` makes no alpha.
