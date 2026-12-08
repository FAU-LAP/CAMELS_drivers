import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_532xx.keysight_532xx_ophyd import Keysight_532xx


def test_components():
    assert set(['frequency', 'period']).issubset(Keysight_532xx.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_532xx.keysight_532xx import subclass
    assert subclass() is not None
