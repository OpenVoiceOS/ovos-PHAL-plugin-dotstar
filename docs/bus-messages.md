# Bus messages
<!-- agent-hint
covers: the bus messages that change the LEDs
source: ovos_PHAL_plugin_dotstar/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: hardware.md
-->

This page lists the bus messages that change the LEDs. The plugin sends no bus messages.

| Message | Handler | Effect on the LEDs |
|---|---|---|
| `recognizer_loop:record_begin` | `on_record_begin` | Starts `listen_animation`. |
| `recognizer_loop:record_end` | `on_record_end` | Stops the animation and turns the LEDs off. |
| `recognizer_loop:audio_output_start` | `on_audio_output_start` | Starts `talking_animation`. |
| `recognizer_loop:audio_output_end` | `on_audio_output_end` | Stops the animation and turns the LEDs off. |
| `enclosure.mouth.think` | `on_think` | Stops the animation and turns the LEDs off. |
| `enclosure.reset` | `on_reset` | Stops the animation and turns the LEDs off. |
| `enclosure.system.reset` | `on_system_reset` | Stops the animation and turns the LEDs off. |

The base class `PHALPlugin` in [`ovos_plugin_manager/templates/phal.py`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/phal.py) connects each message to its handler. After an `enclosure.mouth.events.deactivate` message, the base class ignores `enclosure.mouth.think`.

When the plugin loads, it lights the LEDs in `main_color` for one second. Then it turns them off.

---
[← Prev](configuration.md) · [Home](index.md)
