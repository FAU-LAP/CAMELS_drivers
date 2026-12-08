import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nomad_camels_driver_keysight_33xxx.core import Driver, MODELS, number, scalar, state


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


def test_explicit_waveform_configuration():
    mock = Mock("33622A", {":OUTP2?":"0", ":SOUR2:VOLT:UNIT?":"VRMS"})
    driver = Driver(mock)
    with pytest.raises(RuntimeError):
        driver.set_output(2, True)
    driver.set(2,"waveform","SIN")
    driver.set_load(2,"INF")
    driver.set(2,"frequency",1000)
    driver.set(2,"amplitude",.1)
    driver.set(2,"offset",0)
    driver.set_output(2,True)
    driver.set_output(2,False)
    assert [cmd for kind,cmd in mock.calls if kind=="write"] == [":SOUR2:FUNC SIN", ":OUTP2:LOAD INF", ":SOUR2:FREQ 1000", ":SOUR2:VOLT:UNIT VPP", ":SOUR2:VOLT 0.1", ":SOUR2:VOLT:OFFS 0", ":OUTP2 1", ":OUTP2 0"]


def test_injection_and_invalid_channel():
    mock = Mock("33509B")
    driver = Driver(mock)
    with pytest.raises(ValueError):
        driver.set(1,"waveform","SIN;*RST")
    with pytest.raises(ValueError):
        driver.set(2,"frequency",1000)
    assert not any(kind == "write" for kind, _ in mock.calls)
