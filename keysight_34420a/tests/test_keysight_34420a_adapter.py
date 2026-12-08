import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_34420a.keysight_34420a_ophyd import Keysight_34420a


def test_components():
    assert set(['voltage_dc', 'resistance', 'resistance_4wire']).issubset(Keysight_34420a.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_34420a.keysight_34420a import subclass
    assert subclass() is not None
