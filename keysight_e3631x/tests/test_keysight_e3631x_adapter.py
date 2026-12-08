import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e3631x.keysight_e3631x_ophyd import Keysight_e3631x


def test_declared_components():
    assert set(['voltage_setpoint', 'current_limit', 'output', 'measure_voltage', 'measure_current']).issubset(Keysight_e3631x.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e3631x.keysight_e3631x import subclass
    assert subclass() is not None
