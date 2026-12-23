import ast
from threading import Event

from os.path import exists, expanduser, join
from time import sleep

from ovos_bus_client.message import Message
from ovos_plugin_manager.phal import PHALPlugin
from ovos_plugin_manager.templates.phal import PHALValidator
from ovos_utils.log import LOG
from ovos_config.config import Configuration

from ovos_i2c_detection import is_wm8960, is_respeaker_4mic, is_respeaker_6mic, is_mark_1

from lingua_franca.util.colors import Color
from lingua_franca.internal import load_language

from ovos_PHAL_plugin_dotstar.leds import DotStarLed
from ovos_PHAL_plugin_dotstar.animations import animations


def parse_rgb_literal(value):
    """Read an RGB triple written as a literal, e.g. ``"(255, 0, 0)"``.

    Only a list or tuple of three integers is accepted. Anything else raises,
    which lets the caller fall through to the hex and description forms.

    This is deliberately ``ast.literal_eval`` and not ``eval``. The colour
    reaches here from configuration, and configuration is writable over the
    message bus, so ``eval`` made any string that arrives there run as code.
    """
    parsed = ast.literal_eval(value)
    if not isinstance(parsed, (list, tuple)) or len(parsed) != 3:
        raise ValueError(f"not an RGB triple: {value!r}")
    if not all(isinstance(channel, int) for channel in parsed):
        raise ValueError(f"RGB channels must be integers: {value!r}")
    return tuple(parsed)


# File defined in ovos-i2csound
# https://github.com/OpenVoiceOS/ovos-i2csound/blob/dev/ovos-i2csound#L76
I2C_PLATFORM_FILE = "/etc/OpenVoiceOS/i2c_platform"

# Wiring of the supported HATs (clock pin, data pin, number of LEDs). The actual
# adafruit_dotstar.DotStar objects are built lazily by get_predefined_hat() so
# the module stays importable on hosts without SPI/LED hardware (e.g. CI).
PREDEFINED_HAT_PINS = {
    "WM8960": ("D11", "D10", 3),
    "RESPEAKER4": ("D11", "D10", 12),
    "RESPEAKER6": ("D11", "D10", 12),
    "ADAFRUIT2MIC": ("D6", "D5", 3),
}


def get_predefined_hat(name):
    """
    Instantiate the adafruit_dotstar.DotStar strip for a known HAT.

    Hardware libraries (adafruit_dotstar, board) are imported here rather than at
    module load so the plugin can be imported and unit-tested without LED hardware.

    Parameters:
        name (str): One of the keys in PREDEFINED_HAT_PINS.

    Returns:
        adafruit_dotstar.DotStar: configured LED strip.
    """
    clock, data, num_led = PREDEFINED_HAT_PINS[name]
    from adafruit_dotstar import DotStar
    import board
    return DotStar(getattr(board, clock), getattr(board, data), num_led,
                   brightness=0.2)


def check_i2c_platform():
    if exists(I2C_PLATFORM_FILE):
        with open(I2C_PLATFORM_FILE, "r") as f:
            platform = f.readline().strip()
            LOG.debug(f"platform in check_i2c_platform: {platform}")
            if platform in PREDEFINED_HAT_PINS:
                LOG.debug(f"detected {platform} in i2c_platform")
                return platform
    return None


class DotStarLedControlPluginValidator(PHALValidator):

    @staticmethod
    def validate(config=None):
        # If the user enabled the plugin no need to go further
        """
        Validate the configuration for the DotStar LED control plugin.
        
        Determines whether the plugin should be activated based on configuration and hardware detection.
        
        Parameters:
            config (dict, optional): Plugin configuration dictionary. Defaults to None.
        
        Returns:
            bool: True if the plugin should be enabled, False otherwise.
        
        Conditions for validation:
            1. If plugin is explicitly enabled in configuration
            2. If specific audio hardware is detected (WM8960, ReSpeaker 4-mic, ReSpeaker 6-mic)
            3. Excludes Mark 1 hardware configuration
        
        Logs debug information about validation process.
        """
        if config.get("enabled"):
            LOG.debug("user enabled")
            return True
        # Try a direct hardware check
        if is_wm8960() or is_respeaker_4mic() or is_respeaker_6mic():
            if is_mark_1():
                LOG.debug("Mark 1 detected.  Dotstar is not needed")
                return False
            LOG.debug("direct hardware check")
            return True
        LOG.debug("no validation")
        return False


class DotStarLedControlPlugin(PHALPlugin):
    validator = DotStarLedControlPluginValidator

    lang = Configuration().get("lang", "en")
    try:
        load_language(lang)
    except Exception as e:
        LOG.error(f"Could not load language model {e}")

    def __init__(self, bus=None, config=None):
        super().__init__(bus=bus, name="ovos-PHAL-plugin-dotstar", config=config)
        self._enable_pin = None
        self.active_animation = None
        self.ds = None
        # Check and see if there is a configuration for a specific board
        if self.config.get("dotstar_hat"):
            ds = self.config.get("dotstar_hat")
            if ds in PREDEFINED_HAT_PINS:
                LOG.debug(f"loading {ds} from config")
                try:
                    self.ds = DotStarLed(get_predefined_hat(ds))
                except Exception as e:
                    LOG.error(f"Could not load {ds} from config:  {e}")
            elif isinstance(self.config.get("dotstar_hat"), dict):
                try:
                    from adafruit_dotstar import DotStar
                    self.ds = DotStar(
                        ds["clock_pin"], ds["led_pin"], ds["num_led"], brightness=ds.get("brightness", 0.2))
                    self._enable_pin = ds.get("enable_pin", None)
                except Exception as e:
                    LOG.error(f"Could not create led array:  {e}")
        else:
            try:
                self.ds = DotStarLed(get_predefined_hat(check_i2c_platform()))
            except KeyError as e:
                LOG.debug(f"check_i2c_platform failed {e}")
            except Exception as e:
                LOG.error(e)
        # No manual configuration and i2csound is not installed or failed
        if not self.ds:
            # Direct hardware checks
            if is_wm8960():
                self.ds = DotStarLed(get_predefined_hat("WM8960"))
            elif is_respeaker_4mic():
                self.ds = DotStarLed(get_predefined_hat("RESPEAKER4"))
            elif is_respeaker_6mic():
                self.ds = DotStarLed(get_predefined_hat("RESPEAKER6"))
            # All else fails, fall back to respeker 4mic
            else:
                self.ds = DotStarLed(get_predefined_hat("RESPEAKER4"))

        # Required for ReSpeaker 4/6/8 mic
        if not is_wm8960():
            LOG.debug("enable LED's")
            from gpiozero import LED
            from RPi.GPIO import cleanup
            cleanup(5)
            self._enable_pin = LED(5)
            self._enable_pin.on()

        self.ds.fill(self.main_color.rgb255)
        sleep(1.0)
        self.on_reset()

    @property
    def main_color(self):
        color = self.config.get(
            "main_color", Color.from_description("Mycroft blue"))
        if isinstance(color, str):
            try:
                color = parse_rgb_literal(color)
                color = Color.from_rgb(color[0], color[1], color[2])
            except Exception as e:
                LOG.debug(f"Exception caught parsing an RGB literal {e}")
                try:
                    LOG.debug(color)
                    color = Color.from_hex(color)
                    LOG.debug(color)
                except Exception as e:
                    LOG.debug(f"Exception caught in description {e}")
                    try:
                        color = Color.from_description(color)
                    except Exception as e:
                        LOG.warning(f"could not set color to {color}: {e}")
                        color = Color.from_description("Mycroft blue")
        return color

    @property
    def background_color(self):
        color = self.config.get(
            "background_color", Color.from_description("OVOS red"))
        if isinstance(color, str):
            try:
                color = parse_rgb_literal(color)
                color = Color.from_rgb(color[0], color[1], color[2])
            except Exception as e:
                LOG.debug(f"Exception caught parsing an RGB literal {e}")
                try:
                    color = Color.from_description(color)
                except Exception as e:
                    LOG.debug(f"Exception caught in description {e}")
                    try:
                        color = Color.from_hex(color)
                    except Exception as e:
                        LOG.warning(f"could not set color to {color}: {e}")
                        color = Color.from_description("OVOS red")
        return color

    @property
    def listen_animation(self):
        return self.config.get("listen_animation", "breathe")

    @property
    def talking_animation(self):
        return self.config.get("talking_animation", "blink")

    def on_record_begin(self, message=None):
        self.active_animation = animations[self.listen_animation](
            self.ds, self.main_color)
        self.active_animation.start()

    def on_record_end(self, message=None):
        self.on_reset()

    def on_audio_output_start(self, message=None):
        LOG.debug(animations[self.talking_animation])
        self.active_animation = animations[self.talking_animation](
            self.ds, self.main_color, repeat=True)
        LOG.debug(self.active_animation)
        self.active_animation.start()

    def on_audio_output_end(self, message=None):
        self.on_reset()

    def on_think(self, message=None):
        self.on_reset()

    def on_reset(self, message=None):
        if self.active_animation:
            self.active_animation.stop()
            self.active_animation = None
        self.ds.fill(Color.from_description("black").rgb255)

    def on_system_reset(self, message=None):
        self.on_reset()

    def shutdown(self):
        self.on_reset()
        super().shutdown()
