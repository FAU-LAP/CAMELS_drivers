import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_infiniivision.keysight_infiniivision_ophyd import Keysight_infiniivision


def test_components():
    assert set(['peak_to_peak', 'frequency']).issubset(Keysight_infiniivision.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_infiniivision.keysight_infiniivision import subclass
    assert subclass() is not None
