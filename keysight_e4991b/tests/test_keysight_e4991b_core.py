import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_e4991b.core import Driver, MODELS, number, scalar, state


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



def replies(**changes):
    result={":SENS1:SWE:TYPE?":"LIN",":SENS1:FREQ:DATA?":"1000,2000,3000","*OPC?":"1",":CALC1:DATA:FDAT?":"10,0,20,0,30,0"}
    result.update(changes)
    return result

@pytest.mark.parametrize("mode",["Z","R","X","CP","CS","LS","Q","D"])
def test_sweep(mode):
    m=Mock('E4991B',replies())
    d=Driver(m)
    assert d.frequency(2)==2000
    assert d.measure(mode,2)==20
    assert ("write",":TRIG:SING") in m.calls
    assert ("write",":CALC1:PAR1:DEF "+mode) in m.calls

@pytest.mark.parametrize("point",[0,4,1.5,"1;*RST"])
def test_bad_point(point):
    m=Mock('E4991B',replies())
    with pytest.raises(ValueError): Driver(m).measure("Z",point)
    assert ("write",":TRIG:SING") not in m.calls

@pytest.mark.parametrize("data",["1,2","10,0,9.9e37,0,30,0","10,1,20,0,30,0","10,0,1.#QNB,0,30,0"])
def test_bad_data(data):
    with pytest.raises(ValueError): Driver(Mock('E4991B',replies(**{":CALC1:DATA:FDAT?":data}))).measure("Z",2)

def test_wrong_sweep():
    m=Mock('E4991B',replies(**{":SENS1:SWE:TYPE?":"BIAS"}))
    with pytest.raises(ValueError): Driver(m).measure("Z",1)
    assert not any(k=="write" for k,c in m.calls)

def test_incomplete_sweep():
    with pytest.raises(RuntimeError): Driver(Mock('E4991B',replies(**{"*OPC?":"0"}))).measure("Z",1)
