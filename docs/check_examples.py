"""Compare README.md and docs/ with the source. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ast.parse((ROOT / "ovos_bandpass_transformer" / "__init__.py").read_text())
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
TEXT = {page.relative_to(ROOT).as_posix(): page.read_text() for page in PAGES}

errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


cls = next(n for n in SOURCE.body if isinstance(n, ast.ClassDef))
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
init = methods["__init__"]

defaults = {}
for node in ast.walk(init):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        defaults[node.args[0].value] = node.args[1].value
super_call = next(n for n in ast.walk(init) if isinstance(n, ast.Call)
                  and ast.unparse(n.func) == "super().__init__")
name, priority = super_call.args[0].value, super_call.args[1].value
entry_points = PROJECT["entry-points"]["opm.transformer.audio"]

check(list(entry_points) == [name], f"entry point {list(entry_points)} != name {name}")
check(PROJECT["name"] == name, f"package {PROJECT['name']} != plugin name {name}")

default_config = next(n for n in methods["default_config"].body if isinstance(n, ast.Return))
check(ast.literal_eval(default_config.value) == defaults,
      "default_config differs from the defaults in __init__")

# README key table
rows = re.findall(r"^\| `(\w+)` \| `([^`]+)` \|", TEXT["README.md"], re.M)
table = {key: ast.literal_eval(value) for key, value in rows}
check(table == defaults, f"README table {table} != code {defaults}")
check(all(type(table.get(k)) is type(v) for k, v in defaults.items()),
      "README table writes a default with another type than the code")

# JSON blocks
json_blocks = 0
for page, text in TEXT.items():
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        json_blocks += 1
        section = json.loads(block)["audio_transformers"]
        check(list(section) == [name], f"{page}: JSON names {list(section)}")
        keys = section.get(name, {})
        for key, value in keys.items():
            if key == "active":
                continue
            check(defaults.get(key) == value, f"{page}: JSON {key}={value}")

# Python blocks: imports and method calls exist, config keys exist
python_blocks = 0
for page, text in TEXT.items():
    for block in re.findall(r"```python\n(.*?)```", text, re.S):
        python_blocks += 1
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_bandpass_transformer":
                check([a.name for a in node.names] == [cls.name], f"{page}: bad import")
            if isinstance(node, ast.Call):
                func = ast.unparse(node.func)
                if func.startswith("plugin."):
                    check(func.split(".")[1] in methods, f"{page}: no method {func}")
                if func == cls.name and node.args:
                    for key in node.args[0].keys:
                        check(key.value in defaults, f"{page}: unknown key {key.value}")

# Class reference: priority, name and signatures
reference = TEXT["docs/filter.md"]
check(f"Its name is `{name}`, and its priority is `{priority}`." in reference,
      "filter.md: name or priority differs")
check(f"The plugin has priority `{priority}`." in TEXT["docs/runtime.md"],
      "runtime.md: priority differs")
for method in ("transform", "feed_speech_utterance"):
    node = methods[method]
    args = ", ".join(f"{a.arg}: {ast.unparse(a.annotation)}" for a in node.args.args[1:])
    signature = f"{method}({args}) -> {ast.unparse(node.returns)}"
    signature = signature.replace("Tuple[(bytes, Dict)]", "Tuple[bytes, Dict]")
    check(f"`{signature}`" in reference, f"filter.md: signature {signature} missing")

# Two filter passes: true while feed_speech_utterance calls transform
two_passes = any(isinstance(n, ast.Call) and ast.unparse(n.func) == "self.transform"
                 for n in ast.walk(methods["feed_speech_utterance"]))
check(two_passes, "feed_speech_utterance does not filter: fix the two-pass text")

# Log line of the plugin, with the default settings
log = (f"band-pass [{defaults['low_hz']:.0f}-{defaults['high_hz']:.0f} Hz, "
       f"order {defaults['order']}] filtered <number> bytes of "
       f"{defaults['sample_rate']} Hz audio")
check(log in TEXT["docs/runtime.md"], f"runtime.md: log line differs from '{log}'")

print(f"compared: {len(defaults)} keys, name, priority {priority}, {json_blocks} JSON blocks, "
      f"{python_blocks} Python blocks, 2 signatures, 1 log line, {len(TEXT)} pages")
for error in errors:
    print(f"FAIL: {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
