import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_e4982.core import Driver, MODELS, number, scalar, state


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



@pytest.mark.parametrize("mode",["Z","TZD","RS","X","CP","CS","LS","Q","D"])
def test_measure(mode):
    m=Mock("E4982A", {":STAT:OPER:COND?":"32","*TRG":"0,1.25,99,3,4"})
    assert Driver(m).measure(mode)==1.25
    assert ("write",f":CALC:PAR1:FORM {mode}") in m.calls
    assert ("write",":SOUR:LIST:STAT OFF") in m.calls

@pytest.mark.parametrize("reply",["1,1","2,1","0,9.9e37","0"])
def test_bad_measure(reply):
    with pytest.raises(ValueError): Driver(Mock("E4982A", {":STAT:OPER:COND?":"32","*TRG":reply})).measure("Z")

@pytest.mark.parametrize("point",[0,202,1.5,"1;*RST"])
def test_bad_point(point):
    m=Mock("E4982A")
    with pytest.raises(ValueError): Driver(m).set_point(point)
    assert m.calls==[]

def test_point():
    m=Mock("E4982A")
    Driver(m).set_point(12)
    assert ("write",":SOUR:LIST:POIN 12") in m.calls


def test_trigger_wait_timeout(monkeypatch):
    from nomad_camels_driver_keysight_e4982 import core
    ticks=iter([0,11])
    monkeypatch.setattr(core.time,"monotonic",lambda:next(ticks))
    m=Mock("E4982A",{":STAT:OPER:COND?":"0"})
    with pytest.raises(TimeoutError): Driver(m).measure("Z")
    assert ("query","*TRG") not in m.calls
