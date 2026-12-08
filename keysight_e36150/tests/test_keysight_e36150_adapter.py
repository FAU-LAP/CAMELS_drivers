import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e36150.keysight_e36150_ophyd import Keysight_e36150


def test_components():
    assert set(['measure_voltage', 'measure_current', 'voltage_setpoint', 'current_setpoint', 'output_enabled']).issubset(Keysight_e36150.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e36150.keysight_e36150 import subclass
    assert subclass() is not None
