# Hardware
<!-- agent-hint
covers: supported HATs, the load rules, the choice of HAT, GPIO 5 and other LED plugins
source: ovos_PHAL_plugin_dotstar/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page lists the supported HATs. It tells you when the plugin loads and which HAT settings it uses.

## Supported HATs

| `dotstar_hat` name | HAT | LEDs | Clock pin | Data pin |
|---|---|---|---|---|
| `WM8960` | ReSpeaker 2-mic HAT | 3 | `D11` | `D10` |
| `RESPEAKER4` | ReSpeaker 4-mic HAT | 12 | `D11` | `D10` |
| `RESPEAKER6` | ReSpeaker 6-mic HAT | 12 | `D11` | `D10` |
| `ADAFRUIT2MIC` | Adafruit 2-mic Voice Bonnet | 3 | `D6` | `D5` |

The pin names are the names in the Adafruit `board` module. The plugin sets the brightness of the strip to 0.2.

## When the plugin loads

| `enabled` | Result |
|---|---|
| `false` | `ovos-PHAL` skips the plugin. |
| `true` | The plugin loads. The load decision uses no hardware detection. |
| not set | The plugin loads when an I2C probe finds a supported chip and the device is not a Mycroft Mark 1. |

The I2C probes look for a WM8960 chip (address `0x1a`), a ReSpeaker 4-mic (`0x3b`) or a ReSpeaker 6-mic (`0x35`). The probes are in [`ovos-i2c-detection`](https://github.com/OpenVoiceOS/ovos-i2c-detection/blob/dev/ovos_i2c_detection/__init__.py), and they use `i2cdetect` on bus 1. A device is a Mark 1 when it has the WM8960 chip and its serial port `/dev/ttyAMA0` answers as a Mark 1.

## How the plugin chooses a HAT

```mermaid
flowchart TD
    A{dotstar_hat in the configuration?} -- a HAT name --> B[Use that HAT]
    A -- another string --> E{I2C probe}
    A -- not set --> C{HAT name in the i2c_platform file?}
    C -- yes --> B
    C -- no --> E
    E -- 0x1a answers --> F[WM8960]
    E -- 0x3b answers --> G[RESPEAKER4]
    E -- 0x35 answers --> H[RESPEAKER6]
    E -- no answer --> G
```

The plugin tries the probes in this order: `0x1a`, `0x3b`, `0x35`. It also goes to the probes when it cannot open the strip of the chosen HAT.

If no probe answers, the plugin uses the `RESPEAKER4` settings. This occurs also with `"enabled": true` on a device that has no supported HAT.

### The i2c_platform file

[`ovos-i2csound`](https://github.com/OpenVoiceOS/ovos-i2csound) detects sound HATs and writes a name to `/etc/OpenVoiceOS/i2c_platform`. The plugin reads the first line of this file. The file chooses the HAT, but it does not make the plugin load.

## GPIO 5

When the WM8960 probe finds nothing, the plugin sets GPIO 5 high. The ReSpeaker 4, 6 and 8 mic HATs need this step.

## Other LED plugins

Two archived plugins drive the LEDs of ReSpeaker HATs: [`ovos-PHAL-plugin-respeaker-2mic`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-respeaker-2mic) and [`ovos-PHAL-plugin-respeaker-4mic`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-respeaker-4mic). If one of them is installed, remove it or turn it off:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-respeaker-2mic": {"enabled": false},
    "ovos-PHAL-plugin-respeaker-4mic": {"enabled": false}
  }
}
```

---
[Home](index.md) · [Next →](configuration.md)
