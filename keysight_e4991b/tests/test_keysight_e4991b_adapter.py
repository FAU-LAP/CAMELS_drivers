import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_e4991b.keysight_e4991b_ophyd import Keysight_e4991b


def test_declared_components():
    assert set(['frequency', 'impedance', 'resistance', 'reactance', 'capacitance_parallel', 'capacitance_series', 'inductance_series', 'quality_factor', 'dissipation_factor']).issubset(Keysight_e4991b.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_e4991b.keysight_e4991b import subclass
    assert subclass() is not None
