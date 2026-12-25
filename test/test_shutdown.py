"""Tests for DotStarLedControlPlugin.shutdown()."""
import unittest
from unittest.mock import MagicMock, patch

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

import ovos_PHAL_plugin_dotstar as dotstar


class TestShutdown(unittest.TestCase):
    def _make_plugin(self):
        bus, strip = FakeBus(), MagicMock()
        with patch.object(dotstar, "get_predefined_hat", return_value=strip), \
                patch.object(dotstar, "DotStarLed", return_value=strip), \
                patch.object(dotstar, "is_wm8960", return_value=True), \
                patch.object(dotstar, "sleep"):
            plugin = dotstar.DotStarLedControlPlugin(
                bus=bus, config={"dotstar_hat": "WM8960"})
        return plugin, bus, strip

    def test_shutdown_turns_leds_off_and_unregisters_handlers(self):
        plugin, bus, strip = self._make_plugin()
        strip.fill.reset_mock()
        plugin.shutdown()
        # shutdown turns the strip off instead of raising AttributeError
        strip.fill.assert_called_once_with((0, 0, 0))
        # the bus handlers are gone, so later events no longer touch the strip
        strip.fill.reset_mock()
        bus.emit(Message("recognizer_loop:record_end"))
        bus.emit(Message("recognizer_loop:record_begin"))
        strip.fill.assert_not_called()

    def test_handlers_work_before_shutdown(self):
        plugin, bus, strip = self._make_plugin()
        strip.fill.reset_mock()
        bus.emit(Message("recognizer_loop:record_end"))
        strip.fill.assert_called_once_with((0, 0, 0))


if __name__ == "__main__":
    unittest.main()
