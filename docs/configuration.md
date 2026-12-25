# Colors and animations
<!-- agent-hint
covers: the color forms, the animation names and the known limits of the plugin
source: ovos_PHAL_plugin_dotstar/__init__.py, ovos_PHAL_plugin_dotstar/animations.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page lists the values that `main_color`, `listen_animation` and `talking_animation` accept. It also lists the known limits.

## Colors

`main_color` takes a string in one of these forms:

| Form | Example |
|---|---|
| RGB triple | `"34, 167, 240"` or `"(34, 167, 240)"` |
| Hex value | `"#22A7F0"` |
| Color name | `"blue"` |

The value must be a string. A JSON array stops the plugin from loading.

The English color names of the [`colour`](https://github.com/vaab/colour/blob/0.1.5/colour.py) library, such as `blue` or `darkgreen`, work with each `lang` that lingua-franca supports. Write these names without spaces.

For any other name, the plugin uses [lingua-franca](https://github.com/OpenVoiceOS/ovos-lingua-franca) with the language of the `lang` setting. The library reads a color name in that language only when the folder of the language in [`res/text`](https://github.com/OpenVoiceOS/ovos-lingua-franca/tree/dev/lingua_franca/res/text) holds a `colors.json` file. For each other language in its [list of languages](https://github.com/OpenVoiceOS/ovos-lingua-franca/blob/dev/lingua_franca/internal.py), it reads the English names in `webcolors.json`.

A name that is in none of these lists gives no error. The result can be black, and then the LEDs stay dark.

The default name `Mycroft blue` is in the `en-us` color list of lingua-franca only. If `lang` is not English, use a hex value or an RGB triple.

When lingua-franca does not support the language of `lang`, the plugin can fail to load. No value of `main_color` prevents this.

## Animations

| Name | What the LEDs do | Repeats |
|---|---|---|
| `breathe` | All LEDs get brighter and darker. | yes |
| `chase` | One LED at a time lights, in order. | yes |
| `fill` | The LEDs light one after another and stay on. | no |
| `refill` | The LEDs fill and then clear, in the same order. | yes |
| `bounce` | The LEDs fill, and then clear in the reverse order. | yes |
| `blink` | All LEDs blink twice. | only as `talking_animation` |
| `alternating` | The even LEDs and the odd LEDs light in turns. | yes |

The plugin stops the animation and turns the LEDs off when the recording or the speech ends. A name that is not in this table raises `KeyError` when the message arrives, and no animation runs.

## Known limits

- `background_color` has no effect. No animation receives it.
- When lingua-franca does not support the language of `lang`, the plugin can fail to load. No value of `main_color` prevents this.
- The last step of the `breathe` animation raises `AttributeError`. `breathe` is the default `listen_animation`.
- `dotstar_hat` takes a HAT name only. A JSON object stops the plugin from loading.
- `shutdown()` raises `AttributeError` before it removes the bus handlers. See [issue #30](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dotstar/issues/30).
- The plugin depends on lingua-franca for colors. See [issue #7](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-dotstar/issues/7).

---
[← Prev](hardware.md) · [Home](index.md) · [Next →](bus-messages.md)
