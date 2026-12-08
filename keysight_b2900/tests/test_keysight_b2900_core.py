import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_b2900.core import Driver, MODELS, number, scalar, state


class Mock:
    def __init__(self, model, replies=None):
        self.model = model
        self.replies = replies or {}
        self.calls = []
    def query(self, cmd):
        self.calls.append(("query", cmd))
        if cmd == "*IDN?":
            return f"Keysight Technologies,{self.model},123,1.0"
        if cmd == ":SYST:ERR?":
            return self.replies.get(cmd, '0,"No error"')
        return self.replies[cmd]
    def write(self, cmd):
        self.calls.append(("write", cmd))


@pytest.mark.parametrize("model,count", MODELS.items())
def test_model(model, count):
    mock = Mock(model)
    driver = Driver(mock)
    assert mock.calls == []
    assert driver.channel(count) == count
    with pytest.raises(ValueError):
        driver.channel(count + 1)
    assert not any(kind == "write" for kind, _ in mock.calls)


def test_wrong_model():
    mock = Mock("unknown")
    with pytest.raises(ValueError):
        Driver(mock).channel()
    assert mock.calls == [("query", "*IDN?")]


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "1;*RST", True])
def test_number_rejects_bad_values(value):
    with pytest.raises(ValueError):
        number(value)


@pytest.mark.parametrize("value", ["9.9e37", "nan", "1,2", "inf"])
def test_scalar_rejects_bad_measurements(value):
    with pytest.raises(ValueError):
        scalar(value)


def test_scpi_error():
    mock = Mock(next(iter(MODELS)), {":SYST:ERR?": '-113,"Undefined header"'})
    with pytest.raises(RuntimeError, match="Undefined header"):
        Driver(mock).write(":BAD")


def test_dc_sequence_and_measurement():
    mock = Mock(next(iter(MODELS)), {":OUTP1?": "0", ":SOUR1:FUNC:MODE?": "VOLT", ":MEAS:CURR? (@1)": "2e-6", ":SOUR1:FUNC:SHAP?": "DC", ":SOUR1:VOLT:MODE?": "FIX", ":SOUR1:VOLT?": "0.1", ":SENS1:CURR:PROT?": "0.001"})
    driver = Driver(mock)
    with pytest.raises(RuntimeError):
        driver.set_output(1, True)
    driver.set_mode(1, "VOLT")
    driver.set_level(1, "VOLT", .1)
    driver.set_compliance(1, "CURR", .001)
    driver.set_output(1, True)
    assert driver.measure(1, "CURR") == 2e-6
    driver.set_output(1, False)
    writes = [cmd for kind,cmd in mock.calls if kind == "write"]
    assert writes == [":SOUR1:FUNC:MODE VOLT", ":SOUR1:VOLT:MODE FIX", ":SOUR1:FUNC:SHAP DC", ":SOUR1:VOLT 0.1", ":SENS1:CURR:PROT 0.001", ":OUTP1 1", ":FORM:DATA ASC", ":FORM:ELEM:SENS CURR", ":OUTP1 0"]


def test_mode_change_while_on_rejected():
    mock = Mock(next(iter(MODELS)), {":OUTP1?": "1"})
    with pytest.raises(RuntimeError):
        Driver(mock).set_mode(1, "CURR")
    assert not any(kind == "write" for kind, _ in mock.calls)


def test_changed_readback_blocks_enable():
    mock = Mock(next(iter(MODELS)), {":OUTP1?": "0", ":SOUR1:FUNC:MODE?": "VOLT", ":SOUR1:FUNC:SHAP?": "DC", ":SOUR1:VOLT:MODE?": "FIX", ":SOUR1:VOLT?": "1"})
    driver = Driver(mock)
    driver.set_mode(1, "VOLT")
    driver.set_level(1, "VOLT", .1)
    driver.set_compliance(1, "CURR", .001)
    with pytest.raises(RuntimeError, match="readback"):
        driver.set_output(1, True)
    assert ("write", ":OUTP1 1") not in mock.calls
