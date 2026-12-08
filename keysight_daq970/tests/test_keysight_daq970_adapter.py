import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_daq970.keysight_daq970_ophyd import Keysight_daq970


def test_declared_components():
    assert set(['voltage_dc', 'voltage_ac', 'resistance', 'frequency']).issubset(Keysight_daq970.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_daq970.keysight_daq970 import subclass
    assert subclass() is not None
