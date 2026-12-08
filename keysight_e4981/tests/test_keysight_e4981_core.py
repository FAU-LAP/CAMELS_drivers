import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_e4981.core import Driver, MODELS, number, scalar, state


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



@pytest.mark.parametrize("index,expected", [(0,1e-9),(1,.02)])
def test_measure(index,expected):
    m=Mock("E4981A", {"*TRG":"0,1e-9,.02"})
    assert Driver(m).measure(index)==expected
    assert ("query","*TRG") in m.calls
    assert ("write",":CALC1:FORM CP") in m.calls

@pytest.mark.parametrize("reply", ["1,1,2","0,9.9e37,0","0,1","0,1,2,3"])
def test_bad_measure(reply):
    with pytest.raises(ValueError):
        Driver(Mock("E4981A", {"*TRG":reply})).measure(0)

@pytest.mark.parametrize("value",[120,1000,1000000])
def test_frequency(value):
    m=Mock("E4981A")
    Driver(m).set_frequency(value)
    assert ("write",f":SOUR:FREQ {value:.12g}") in m.calls

def test_bad_frequency():
    m=Mock("E4981A")
    with pytest.raises(ValueError): Driver(m).set_frequency(500)
    assert m.calls==[]
