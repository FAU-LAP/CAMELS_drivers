import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_b2960.keysight_b2960_ophyd import Keysight_b2960


def test_declared_components():
    assert set(['source_mode', 'source_voltage', 'source_current', 'voltage_compliance', 'current_compliance', 'output', 'measure_voltage', 'measure_current']).issubset(Keysight_b2960.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_b2960.keysight_b2960 import subclass
    assert subclass() is not None
