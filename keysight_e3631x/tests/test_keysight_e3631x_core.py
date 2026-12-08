import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_e3631x.core import Driver, MODELS, number, scalar, state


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



def off_replies(): return {f":OUTP? (@{i})":"0" for i in (1,2,3)}

@pytest.mark.parametrize("model,ch,mode,value",[("E36311A",3,"VOLT",-25),("E36312A",3,"VOLT",25),("E36313A",1,"CURR",10),("E36312A",2,"CURR",1)])
def test_setpoint(model,ch,mode,value):
    m=Mock(model,off_replies())
    Driver(m).set_level(ch,mode,value)
    assert ("write",f":{mode} {value:.12g},(@{ch})") in m.calls

@pytest.mark.parametrize("model,ch,mode,value",[("E36311A",3,"VOLT",1),("E36312A",1,"VOLT",7),("E36313A",3,"CURR",3),("E36312A",1,"CURR",-1)])
def test_bad_setpoint(model,ch,mode,value):
    m=Mock(model,off_replies())
    with pytest.raises(ValueError): Driver(m).set_level(ch,mode,value)
    assert not any(k=="write" for k,c in m.calls)

def test_output_enable_blocked_and_global_off():
    m=Mock("E36311A")
    d=Driver(m)
    with pytest.raises(RuntimeError): d.set_output(1,True)
    d.set_output(2,False)
    assert [c for k,c in m.calls if k=="write"]==[":OUTP OFF,(@1:3)"]

def test_live_change_blocked():
    r=off_replies(); r[":OUTP? (@2)"]="1"
    m=Mock("E36312A",r)
    with pytest.raises(RuntimeError): Driver(m).set_level(1,"VOLT",1)
    assert not any(k=="write" for k,c in m.calls)

def test_readback():
    m=Mock("E36313A",{":MEAS:VOLT? (@2)":"1.23",":CURR? (@2)":".05"})
    d=Driver(m)
    assert d.measure(2,"VOLT")==1.23
    assert d.level(2,"CURR")==.05
