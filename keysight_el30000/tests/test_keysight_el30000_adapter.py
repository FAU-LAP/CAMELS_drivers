import pytest
pytest.importorskip("ophyd")
pytest.importorskip("nomad_camels")
from nomad_camels_driver_keysight_el30000.keysight_el30000_ophyd import Keysight_el30000


def test_components():
    assert set(['measure_voltage', 'measure_current', 'measure_power', 'input_enabled']).issubset(Keysight_el30000.component_names)


def test_registration():
    pytest.importorskip("PySide6")
    from nomad_camels_driver_keysight_el30000.keysight_el30000 import subclass
    assert subclass() is not None
