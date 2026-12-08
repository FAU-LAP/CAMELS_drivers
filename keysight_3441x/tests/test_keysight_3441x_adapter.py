import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_3441x.keysight_3441x_ophyd import Keysight_3441x


def test_components():
    assert set(['voltage_dc', 'voltage_ac', 'current_dc', 'current_ac', 'resistance', 'resistance_4wire']).issubset(Keysight_3441x.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_3441x.keysight_3441x import subclass
    assert subclass() is not None
