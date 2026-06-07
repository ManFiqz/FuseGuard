"""
GPIO monitor — reads reed switch states and reports changes.

Reed switch wiring (per breaker):
  Pi GPIO pin ──── one terminal of reed switch ──── GND
  (internal pull-up enabled; pin reads LOW when switch is closed)

States returned:
  "ON"      — reed switch closed (MCB is in normal ON position)
  "TRIPPED" — reed switch open   (MCB has tripped, circuit disconnected)
"""

import logging
from config import BREAKER_PINS, MOCK_GPIO

logger = logging.getLogger(__name__)


# ── Mock GPIO (non-Pi development) ───────────────────────────────────────────

class _MockButton:
    """Simulates a reed switch for testing without real hardware."""
    def __init__(self, pin: int):
        self.pin = pin
        self.is_pressed = True  # start as ON (closed)

    def close(self):
        pass


class MockButtonFactory:
    """
    Lets you flip mock switches from a test script or the REPL.

    Example:
        from gpio_monitor import MockButtonFactory
        MockButtonFactory.trip(17)   # simulate B1 trip
        MockButtonFactory.reset(17)  # simulate B1 reset
    """
    _buttons: dict = {}

    @classmethod
    def get(cls, pin: int) -> _MockButton:
        if pin not in cls._buttons:
            cls._buttons[pin] = _MockButton(pin)
        return cls._buttons[pin]

    @classmethod
    def trip(cls, pin: int):
        if pin in cls._buttons:
            cls._buttons[pin].is_pressed = False
            logger.info("[MOCK] Pin %d → TRIPPED", pin)

    @classmethod
    def reset(cls, pin: int):
        if pin in cls._buttons:
            cls._buttons[pin].is_pressed = True
            logger.info("[MOCK] Pin %d → ON", pin)


# ── GPIOMonitor ───────────────────────────────────────────────────────────────

class GPIOMonitor:
    """
    Polls reed switch pins and detects state changes.

    Usage:
        monitor = GPIOMonitor()
        states  = monitor.read_all()       # {"B1": "ON", "B2": "TRIPPED", ...}
        changes = monitor.poll_changes()   # only changed keys since last call
        monitor.close()
    """

    def __init__(self):
        self._pin_map = BREAKER_PINS
        self._buttons: dict = {}

        if MOCK_GPIO:
            logger.warning("MOCK GPIO mode — no real hardware required")
            for label, pin in self._pin_map.items():
                self._buttons[label] = MockButtonFactory.get(pin)
        else:
            self._init_real_gpio()

        self._last = self._read_raw()
        logger.info("Initial breaker states: %s", self._last)

    def _init_real_gpio(self):
        from gpiozero import Button
        for label, pin in self._pin_map.items():
            try:
                # pull_up=True: pin HIGH when open (TRIPPED), LOW when closed (ON)
                self._buttons[label] = Button(pin, pull_up=True, bounce_time=0.05)
                logger.info("GPIO %d assigned to breaker %s", pin, label)
            except Exception as exc:
                logger.error("Failed to init GPIO %d for %s: %s", pin, label, exc)

    def _read_raw(self) -> dict:
        states = {}
        for label, btn in self._buttons.items():
            # is_pressed=True → pin LOW (switch closed) → MCB ON
            states[label] = "ON" if btn.is_pressed else "TRIPPED"
        return states

    def read_all(self) -> dict:
        """Return current state of every breaker."""
        return self._read_raw()

    def poll_changes(self) -> dict:
        """
        Return only labels whose state changed since the last call.
        Updates internal baseline automatically.
        """
        current = self._read_raw()
        changed = {k: v for k, v in current.items() if self._last.get(k) != v}
        if changed:
            self._last.update(changed)
            logger.info("Changes: %s", changed)
        return changed

    def close(self):
        for btn in self._buttons.values():
            try:
                btn.close()
            except Exception:
                pass
        logger.info("GPIO monitor closed")
