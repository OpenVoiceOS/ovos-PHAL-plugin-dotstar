# AGENTS.md

`ovos-PHAL-plugin-dotstar` is an OVOS PHAL plugin that drives the DotStar LEDs of ReSpeaker HATs and the Adafruit 2-mic Voice Bonnet.

## Map

| Path | Content |
|---|---|
| `ovos_PHAL_plugin_dotstar/__init__.py` | HAT table, validator, plugin class, color settings |
| `ovos_PHAL_plugin_dotstar/animations.py` | The animation classes and the `animations` name table |
| `ovos_PHAL_plugin_dotstar/leds.py` | `DotStarLed`, the `AbstractLed` wrapper of the strip |
| `version.py` | Package version. The release workflows write it. |
| `pyproject.toml` | Dependencies and the `opm.phal` entry point |
| `test/` | Unit tests. They use a fake strip and need no hardware. |
| `docs/` | User documentation. Start at `docs/index.md`. |

## Test and lint

Tests, from `.github/workflows/build-tests.yml` (Python 3.11 to 3.14, extra `test`, path `test`):

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v
```

Lint, from `.github/workflows/lint.yml` (the shared workflow runs ruff and actionlint, and only an actionlint finding fails the job):

```bash
ruff check . --exclude _gh_automations
actionlint -no-color -shellcheck= -pyflakes=
```

Documentation tables against the code:

```bash
python3 docs/check_examples.py
```

The other checks in `.github/workflows/` are the OPM plugin check, repo health, license check, pip audit and release preview.

## Rules that the tests enforce

- The package imports without the LED and GPIO libraries. Import `adafruit_dotstar`, `board`, `gpiozero` and `RPi.GPIO` inside the functions that use them.
- `PREDEFINED_HAT_PINS` holds `WM8960`, `RESPEAKER4`, `RESPEAKER6` and `ADAFRUIT2MIC`, each as clock pin, data pin and LED count.
- `get_predefined_hat` raises `KeyError` for an unknown name.
- `animations` holds `breathe`, `chase`, `fill`, `refill`, `bounce`, `blink` and `alternating`.
- `parse_rgb_literal` returns a tuple of three integers and raises for every other input.

## Release

`.github/workflows/release_workflow.yml` publishes an alpha release when a pull request merges into `dev`. `.github/workflows/publish_stable.yml` publishes a stable release from `master`.
