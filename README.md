# ovos-PHAL-plugin-dotstar
<!-- agent-hint
covers: what the plugin does, how to install it and its mycroft.conf keys
source: ovos_PHAL_plugin_dotstar/__init__.py, ovos_PHAL_plugin_dotstar/animations.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin drives the DotStar LEDs on a ReSpeaker microphone HAT or an Adafruit 2-mic Voice Bonnet. The LEDs show when the device records speech and when it speaks.

## Install

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-dotstar
```

The flag is necessary because the plugin needs a pre-release of `ovos-lingua-franca`. The stable release of the plugin is also older than these pages.

Install the package in the Python environment that runs [`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL). Then restart `ovos-PHAL`.

The plugin needs:

- An ARM Linux board. The LED and GPIO libraries install only on `aarch64`, `armv7l` and `armv6l`.
- `i2cdetect` from `i2c-tools`, for hardware detection.
- One of the [supported HATs](docs/hardware.md).

## Configuration

The plugin loads on its own when it detects a ReSpeaker 4-mic or 6-mic HAT or a WM8960 sound chip. It does not load on its own on a Mycroft Mark 1. To load it without that check, add this to `~/.config/mycroft/mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-dotstar": {
      "enabled": true,
      "main_color": "#22A7F0",
      "listen_animation": "breathe",
      "talking_animation": "blink"
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `enabled` | not set | `true` loads the plugin with no detection check. `false` keeps it off. |
| `dotstar_hat` | not set | Names the HAT: `WM8960`, `RESPEAKER4`, `RESPEAKER6` or `ADAFRUIT2MIC`. |
| `main_color` | `"Mycroft blue"` | [Color](docs/configuration.md#colors) of the animations. |
| `background_color` | `"OVOS red"` | No effect. |
| `listen_animation` | `"breathe"` | [Animation](docs/configuration.md#animations) while the device records speech. |
| `talking_animation` | `"blink"` | [Animation](docs/configuration.md#animations) while the device speaks. |

If `lang` is not English, set `main_color` to a hex value or an RGB value. The plugin can fail to load when lingua-franca does not support the language of `lang`: see [Colors](docs/configuration.md#colors).

## Example: Adafruit 2-mic Voice Bonnet

The bonnet wires its LEDs to other pins than the ReSpeaker 2-mic HAT, and hardware detection does not select it. Set the HAT name:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-dotstar": {
      "dotstar_hat": "ADAFRUIT2MIC"
    }
  }
}
```

## Documentation

| Page | What you get there |
|---|---|
| [Hardware](docs/hardware.md) | Supported HATs, how the plugin chooses one, other LED plugins |
| [Colors and animations](docs/configuration.md) | Color forms, animation names and known limits |
| [Bus messages](docs/bus-messages.md) | What each message does to the LEDs |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | How `ovos-PHAL` loads and configures plugins |

## Credits

builderjer wrote the plugin.

## License

The license is [MIT](LICENSE).
