import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_daq970.core import Driver, MODELS, number, scalar, state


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



@pytest.mark.parametrize("mode",["VOLT:DC","VOLT:AC","RES","FREQ"])
def test_measure(mode):
    m=Mock("DAQ970A",{":SYST:CTYP? 1":"Keysight Technologies,DAQM901A,123,1.0",f":MEAS:{mode}? (@101)":"2.5"})
    assert Driver(m).measure(101,mode)==2.5
    assert ("write",":FORM:READ:CHAN OFF") in m.calls

@pytest.mark.parametrize("channel",[100,121,401,101.2,"101;*RST"])
def test_bad_channel(channel):
    m=Mock("DAQ973A")
    with pytest.raises(ValueError): Driver(m).measure(channel,"VOLT:DC")
    assert m.calls==[]

@pytest.mark.parametrize("module,channel",[("DAQM903A",101),("DAQM902A",117),("NONE",101)])
def test_wrong_module(module,channel):
    m=Mock("DAQ970A",{":SYST:CTYP? 1":module})
    with pytest.raises(ValueError): Driver(m).measure(channel,"VOLT:DC")
    assert not any(k=="write" for k,c in m.calls)

def test_second_slot():
    m=Mock("DAQ973A",{":SYST:CTYP? 2":"Keysight,DAQM902A,123,1",":MEAS:RES? (@216)":"100"})
    assert Driver(m).measure(216,"RES")==100

def test_bad_reading():
    m=Mock("DAQ970A",{":SYST:CTYP? 1":"DAQM901A",":MEAS:VOLT:DC? (@101)":"9.9e37"})
    with pytest.raises(ValueError): Driver(m).measure(101,"VOLT:DC")


def test_ac_voltage_restricted():
    m=Mock("DAQ970A",{":SYST:CTYP? 1":"Keysight,DAQM902A,0,1.0"})
    with pytest.raises(ValueError): Driver(m).measure(101,"VOLT:AC")
    assert not any(k=="write" for k,c in m.calls)
