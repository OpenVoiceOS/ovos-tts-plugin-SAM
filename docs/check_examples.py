#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source files.

Reads the sources as text or AST and never imports the package.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = (ROOT / "ovos_tts_plugin_SAM" / "__init__.py").read_text()
TREE = ast.parse(MODULE)
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())
DOCKERFILE = (ROOT / "Dockerfile").read_text()
README = (ROOT / "README.md").read_text()
PAGES = {p.name: p.read_text() for p in sorted((ROOT / "docs").glob("*.md"))}
ALL = {"README.md": README, **PAGES}

# Keys that the TTS base class of ovos-plugin-manager reads, not this repository.
BASE_CLASS_KEYS = {"lang", "enable_cache", "sentence_tokenize"}

failures = []


def check(what, expected, found):
    if expected == found:
        print(f"ok   {what}")
    else:
        failures.append(what)
        print(f"FAIL {what}\n     source: {expected}\n     page:   {found}")


def function(name):
    return next(n for n in ast.walk(TREE) if isinstance(n, ast.FunctionDef) and n.name == name)


def assigned(name):
    return next(n.value for n in TREE.body
                if isinstance(n, ast.Assign) and n.targets[0].id == name)


def rows(text, header):
    """Cells of the table whose header row starts with `header`, without backticks."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip().replace("`", "") for cell in line.strip("|").split("|")])
    return out


def presets():
    """voice -> (pitch, speed, mouth, throat, gender), from get_voice_params."""
    body = function("get_voice_params").body
    order = ("pitch", "speed", "mouth", "throat")
    default = {n.targets[0].id: n.value.value for n in body if isinstance(n, ast.Assign)}
    values = {}
    node = next(n for n in body if isinstance(n, ast.If))
    while node:
        name = node.test.comparators[0].value
        own = dict(default, **{n.targets[0].id: n.value.value for n in node.body})
        values[name] = own
        node = node.orelse[0] if node.orelse else None
    out = {}
    for entry in ast.literal_eval(assigned("SAMTTSPluginConfig"))["en"]:
        own = values.get(entry["voice"].lower(), default)
        out[entry["voice"]] = tuple(str(own[k]) for k in order) + (entry["meta"]["gender"],)
    return out


VOICES = presets()
check("voices.md preset table", VOICES,
      {r[0]: tuple(r[1:]) for r in rows(PAGES["voices.md"], "| Voice |")})

keys = set(re.findall(r'self\.config\.get\("(\w+)"', MODULE))
if "self.voice" in MODULE:
    keys.add("voice")
check("README configuration keys", sorted(keys | BASE_CLASS_KEYS),
      sorted(r[0] for r in rows(README, "| Key |")))

entry_points = sorted(
    [group, name, obj]
    for group, items in PYPROJECT["project"]["entry-points"].items()
    for name, obj in items.items())
check("python.md entry point table", entry_points,
      sorted(rows(PAGES["python.md"], "| Group |")))

plugin_names = set(PYPROJECT["project"]["entry-points"]["opm.tts"])
for page, text in ALL.items():
    for number, block in enumerate(re.findall(r"```json\n(.*?)```", text, re.S), 1):
        tts = json.loads(block)["tts"]
        voice = tts[tts["module"]].get("voice")
        check(f"{page} json block {number}: module and voice", (True, True),
              (tts["module"] in plugin_names, voice is None or voice in VOICES))

top_level = {n.name for n in TREE.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
methods = {n.name for n in ast.walk(TREE) if isinstance(n, ast.FunctionDef)}
for page, text in ALL.items():
    for number, block in enumerate(re.findall(r"```python\n(.*?)```", text, re.S), 1):
        if block.startswith("get_tts("):
            continue
        code = ast.parse(block)
        imported = {a.name for n in ast.walk(code) if isinstance(n, ast.ImportFrom)
                    and n.module == "ovos_tts_plugin_SAM" for a in n.names}
        called = {n.func.attr for n in ast.walk(code) if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Attribute)
                  and getattr(n.func.value, "id", "") == "tts"} - {"get_tts", "set_voice"}
        voices = {k.value.value for n in ast.walk(code) if isinstance(n, ast.Call)
                  for k in n.keywords if k.arg == "voice"}
        check(f"{page} python block {number}: imports, methods, voices", (set(), set(), set()),
              (imported - top_level, called - methods, voices - set(VOICES)))

args = function("get_tts").args
plain = [a.arg for a in args.args[:len(args.args) - len(args.defaults)]]
with_default = [f"{a.arg}={d.value}" for a, d in
                zip(args.args[len(plain):], args.defaults)]
check("python.md get_tts signature", f"get_tts({', '.join(plain + with_default)})",
      next(line for line in PAGES["python.md"].splitlines() if line.startswith("get_tts(")))

subtags = sorted(ast.literal_eval(assigned("_ENGLISH_SUBTAGS").args[0]))
sentence = re.search(r"first part is `(\w+)` or `(\w+)`", PAGES["voices.md"])
check("voices.md English subtags", subtags, sorted(sentence.groups()))

port = re.search(r"^EXPOSE (\d+)", DOCKERFILE, re.M).group(1)
ports = re.findall(r"localhost:(\d+)|-p (\d+):", PAGES["docker.md"])
check("docker.md port", {port}, {a or b for a, b in ports})
default_voice = re.search(r"^ARG SAM_VOICE=(.+)$", DOCKERFILE, re.M).group(1)
check("docker.md default voice", default_voice,
      re.search(r"The default voice is `([^`]+)`", PAGES["docker.md"]).group(1))

binary = PAGES["binary.md"]
flags = re.search(r'return "(-\w+)" in usage and "(-\w+)" in usage', MODULE).groups()
check("binary.md usage flags", flags,
      re.search(r"output holds `(-\w+)` and `(-\w+)`", binary).groups())
install_path = re.search(r"expanduser\('(~/[^']+/sam)'\)", MODULE).group(1)
check("binary.md install path", {install_path}, set(re.findall(r"~/[\w./]*sam", binary)))
workflow = (ROOT / ".github" / "workflows" / "build-tests.yml").read_text()
packages = set(re.search(r"system_deps: '([^']+)'", workflow).group(1).split())
for page in ("README.md", "binary.md"):
    check(f"{page} build packages", packages,
          set(re.search(r"apt-get install (.+)", ALL[page]).group(1).split()))
words = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
check("index.md preset count", words[len(VOICES)],
      re.search(r"with (\w+) voice presets", PAGES["index.md"]).group(1))

sys.exit(1 if failures else 0)
