import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e4982.keysight_e4982_ophyd import Keysight_e4982


def test_declared_components():
    assert set(['measurement_point', 'impedance', 'phase', 'resistance', 'reactance', 'capacitance_parallel', 'capacitance_series', 'inductance_series', 'quality_factor', 'dissipation_factor']).issubset(Keysight_e4982.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e4982.keysight_e4982 import subclass
    assert subclass() is not None
