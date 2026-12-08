"""Exercise the real CAMELS adapter when its dependencies are installed."""
import pytest

pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")

from nomad_camels_driver_keysight_truevolt.keysight_truevolt_ophyd import (
    CHANNEL_MODES, Keysight_Truevolt,
)
from nomad_camels_driver_keysight_truevolt.truevolt_core import MODES


def test_channel_declarations():
    assert set(CHANNEL_MODES.values()) == set(MODES)
    assert set(CHANNEL_MODES).issubset(Keysight_Truevolt.component_names)
    assert {"nPLC", "device_ID", "error"}.issubset(Keysight_Truevolt.component_names)


def test_camels_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_truevolt.keysight_truevolt import subclass

    assert subclass() is not None
