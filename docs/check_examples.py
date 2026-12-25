#!/usr/bin/env python3
"""Compare the tables and JSON blocks of the docs with the source files."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_PHAL_plugin_dotstar"
OTHER_PLUGINS = {"ovos-PHAL-plugin-respeaker-2mic", "ovos-PHAL-plugin-respeaker-4mic"}
errors = []


def check(name, documented, code):
    if documented != code:
        errors.append(f"{name}: docs {documented!r} != code {code!r}")
    print(f"compared {name}: {len(code) if isinstance(code, (dict, list)) else 1} item(s)")


def assigned(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and node.targets[0].id == name:
            return node.value
    raise SystemExit(f"{name} not found")


def rows(page, first_header):
    """Cells of each body row of the table whose first header is first_header."""
    lines = (ROOT / page).read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"| {first_header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip().replace("`", "") for c in line.strip("|").split("|")])
    return out


init_text = (PKG / "__init__.py").read_text()
init = ast.parse(init_text)
classes = {n.name: n for n in init.body if isinstance(n, ast.ClassDef)}
plugin = classes["DotStarLedControlPlugin"]
animations = [k.value for k in assigned(ast.parse((PKG / "animations.py").read_text()), "animations").keys]

keys = {}
for cls in classes.values():
    for node in ast.walk(cls):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and ast.unparse(node.func.value) in ("config", "self.config")):
            continue
        default = "not set"
        if len(node.args) > 1:
            value = node.args[1]
            value = value.args[0] if isinstance(value, ast.Call) else value
            default = f'"{value.value}"'
        keys[node.args[0].value] = default
check("README keys and defaults", {r[0]: r[1] for r in rows("README.md", "Key")}, keys)

pins = ast.literal_eval(assigned(init, "PREDEFINED_HAT_PINS"))
check("HAT table", {r[0]: (r[3], r[4], int(r[2])) for r in rows("docs/hardware.md", "`dotstar_hat` name")}, pins)

check("animation table", [r[0] for r in rows("docs/configuration.md", "Name")], animations)

handlers = [n.name for n in plugin.body if isinstance(n, ast.FunctionDef) and n.name.startswith("on_")]
check("handler column", sorted(r[1] for r in rows("docs/bus-messages.md", "Message")), sorted(handlers))

hardware = (ROOT / "docs/hardware.md").read_text()
brightness = re.search(r"brightness=([\d.]+)\)", init_text).group(1)
check("brightness", re.search(r"brightness of the strip to ([\d.]+)\.", hardware).group(1), brightness)
platform_file = ast.literal_eval(assigned(init, "I2C_PLATFORM_FILE"))
check("i2c_platform path", platform_file in hardware, True)

project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
entry = next(iter(project["entry-points"]["opm.phal"]))
machines = sorted({m for d in project["dependencies"] for m in re.findall(r"platform_machine == '(\w+)'", d)})
board_line = next(l for l in (ROOT / "README.md").read_text().splitlines() if l.startswith("- An ARM Linux board"))
check("ARM machines", sorted(re.findall(r"`(\w+)`", board_line)), machines)

blocks = 0
for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
    for block in re.findall(r"^```json\n(.*?)^```", page.read_text(), re.S | re.M):
        blocks += 1
        for name, config in json.loads(block)["PHAL"].items():
            if name not in {entry} | OTHER_PLUGINS:
                errors.append(f"{page.name}: unknown plugin name {name}")
            if set(config) - set(keys):
                errors.append(f"{page.name}: unknown keys {sorted(set(config) - set(keys))}")
            for key in ("listen_animation", "talking_animation"):
                if key in config and config[key] not in animations:
                    errors.append(f"{page.name}: unknown animation {config[key]}")
            if name == entry and config.get("dotstar_hat", "WM8960") not in pins:
                errors.append(f"{page.name}: unknown HAT {config['dotstar_hat']}")
print(f"compared JSON blocks: {blocks}")

for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
