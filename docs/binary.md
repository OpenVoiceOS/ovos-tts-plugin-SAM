# The sam program
<!-- agent-hint
covers: how the plugin finds, checks and builds the sam program
source: ovos_tts_plugin_SAM/__init__.py, .github/workflows/build-tests.yml, Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md, docs/docker.md
-->

This page tells you which `sam` program the plugin runs, and what it needs to build one. The plugin package holds no `sam` program.

## Search order

The plugin looks for the program at the first synthesis, not at load. It tries these paths in order:

1. The `binary` configuration key.
2. `sam` on the `PATH`.
3. `~/.local/bin/sam`.

The plugin runs each file that it finds with no argument. It accepts the file when the output holds `-pitch` and `-throat`. A different program with the name `sam`, for example the AWS SAM CLI, does not pass this check.

```mermaid
flowchart TD
    A[first synthesis] --> B{a path passes the check?}
    B -->|yes| C[run that program]
    B -->|no| D[build vidarh/SAM]
    D --> E["run ~/.local/bin/sam"]
```

The `binary` key needs a full path, because the plugin does not expand `~` in it. A `binary` value that fails the check gives no error: the plugin tries the next path.

## Automatic build

When no path passes the check, the plugin clones [vidarh/SAM](https://github.com/vidarh/SAM), runs `make` and copies the result to `~/.local/bin/sam`. The build needs:

- network access
- `git`
- `make` and a C compiler
- the SDL 1.2 development files

On Debian:

```bash
sudo apt-get install build-essential git libsdl1.2-dev
```

A failed build raises an error from the synthesis call. The next call tries again.

## A file in the way

The build does not replace a file at `~/.local/bin/sam`. When that file is a different program, the plugin runs it, and you get no audio. Set `binary` to the path of a vidarh/SAM program, or move the other file.

---

[← Prev](voices.md) · [Home](index.md) · [Next →](python.md)
