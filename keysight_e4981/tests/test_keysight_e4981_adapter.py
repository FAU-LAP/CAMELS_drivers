import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e4981.keysight_e4981_ophyd import Keysight_e4981


def test_declared_components():
    assert set(['frequency', 'capacitance_parallel', 'dissipation_factor']).issubset(Keysight_e4981.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e4981.keysight_e4981 import subclass
    assert subclass() is not None
