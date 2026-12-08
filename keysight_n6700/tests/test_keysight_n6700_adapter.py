import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_n6700.keysight_n6700_ophyd import Keysight_n6700


def test_components():
    assert set(['measure_voltage', 'measure_current', 'voltage_setpoint', 'current_setpoint', 'output_enabled', 'module_ID']).issubset(Keysight_n6700.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_n6700.keysight_n6700 import subclass
    assert subclass() is not None
