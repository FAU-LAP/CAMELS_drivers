import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e4980.keysight_e4980_ophyd import Keysight_e4980


def test_declared_components():
    assert set(['frequency', 'test_voltage', 'capacitance_parallel', 'dissipation_parallel', 'capacitance_series', 'dissipation_series', 'resistance', 'reactance']).issubset(Keysight_e4980.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e4980.keysight_e4980 import subclass
    assert subclass() is not None
