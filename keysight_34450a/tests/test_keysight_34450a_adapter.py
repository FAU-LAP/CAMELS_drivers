import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_34450a.keysight_34450a_ophyd import Keysight_34450a


def test_components():
    assert set(['voltage_dc', 'voltage_ac', 'current_dc', 'current_ac', 'resistance', 'resistance_4wire']).issubset(Keysight_34450a.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_34450a.keysight_34450a import subclass
    assert subclass() is not None
