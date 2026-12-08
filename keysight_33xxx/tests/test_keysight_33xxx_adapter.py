import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_33xxx.keysight_33xxx_ophyd import Keysight_33xxx


def test_declared_components():
    assert set(['waveform', 'frequency', 'amplitude', 'offset', 'load', 'output']).issubset(Keysight_33xxx.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_33xxx.keysight_33xxx import subclass
    assert subclass() is not None
