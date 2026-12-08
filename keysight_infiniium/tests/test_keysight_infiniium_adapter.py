import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_infiniium.keysight_infiniium_ophyd import Keysight_infiniium


def test_components():
    assert set(['peak_to_peak']).issubset(Keysight_infiniium.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_infiniium.keysight_infiniium import subclass
    assert subclass() is not None
