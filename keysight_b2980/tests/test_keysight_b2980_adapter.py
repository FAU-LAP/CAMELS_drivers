import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_b2980.keysight_b2980_ophyd import Keysight_b2980


def test_declared_components():
    assert set(['input_enabled', 'measure_current', 'measure_charge', 'measure_voltage']).issubset(Keysight_b2980.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_b2980.keysight_b2980 import subclass
    assert subclass() is not None
