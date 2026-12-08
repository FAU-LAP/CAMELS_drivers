import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_b2980.core import Driver, MODELS, number, scalar, state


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


def test_current_requires_explicit_input():
    mock = Mock("B2981A", {":INP?":"0", ":MEAS:CURR?":"1e-12"})
    driver = Driver(mock)
    with pytest.raises(RuntimeError):
        driver.measure("CURR")
    driver.set_input(True)
    mock.replies[":INP?"] = "1"
    assert driver.measure("CURR") == 1e-12
    assert ("write", ":FORM:ELEM:SENS CURR") in mock.calls


@pytest.mark.parametrize("mode", ["CHAR", "VOLT"])
def test_picoammeter_capability(mode):
    mock = Mock("B2983A")
    with pytest.raises(ValueError):
        Driver(mock).measure(mode)
    assert not any(kind == "write" for kind, _ in mock.calls)
