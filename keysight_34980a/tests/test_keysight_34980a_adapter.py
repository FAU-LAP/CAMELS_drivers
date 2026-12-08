import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_34980a.keysight_34980a_ophyd import Keysight_34980a


def test_components():
    assert set(['voltage_dc', 'voltage_ac', 'resistance']).issubset(Keysight_34980a.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_34980a.keysight_34980a import subclass
    assert subclass() is not None
