import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_e4980.core import Driver, MODELS, number, scalar, state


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


@pytest.mark.parametrize("mode,index,expected", [("CPD",0,1e-9),("CPD",1,.02),("RX",0,1e-9),("CSD",1,.02)])
def test_trigger_fetch(mode,index,expected):
    mock = Mock("E4980A", {":BIAS:STAT?":"0", ":FETC?":"1e-9,.02,0"})
    assert Driver(mock).measure(mode,index) == expected
    assert [cmd for kind,cmd in mock.calls if kind == "write"] == [":ABOR", ":INIT:CONT OFF", ":FORM:DATA ASC", ":COMP:STAT OFF", f":FUNC:IMP:TYPE {mode}", ":TRIG:SOUR BUS", ":INIT:IMM", ":TRIG:IMM"]


@pytest.mark.parametrize("reply", ["1,2,1", "9.9e37,0,0", "1,2", "1,2,0,4"])
def test_bad_fetch(reply):
    with pytest.raises(ValueError):
        Driver(Mock("E4980AL", {":BIAS:STAT?":"0", ":FETC?":reply})).measure("RX",0)


def test_bias_on_blocked():
    mock = Mock("E4980A", {":BIAS:STAT?":"1"})
    with pytest.raises(RuntimeError):
        Driver(mock).measure("CPD",0)
    assert not any(kind == "write" for kind, _ in mock.calls)
