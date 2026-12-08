import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_b1500.keysight_b1500_ophyd import Keysight_b1500


def test_components():
    assert set(['module_inventory']).issubset(Keysight_b1500.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_b1500.keysight_b1500 import subclass
    assert subclass() is not None
