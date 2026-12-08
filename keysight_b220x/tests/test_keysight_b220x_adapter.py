import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_b220x.keysight_b220x_ophyd import Keysight_b220x


def test_components():
    assert set(['relay_closed']).issubset(Keysight_b220x.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_b220x.keysight_b220x import subclass
    assert subclass() is not None
