import pytest
from nomad_camels_driver_keysight_n6705.core import Driver, MODELS, scalar


class Fake:
    def __init__(self, model='N6705A', replies=None, error='0,"No error"'):
        self.model = model
        self.replies = replies or {}
        self.error = error
        self.calls = []

    def query(self, command):
        self.calls.append(command)
        if command == "*IDN?":
            return f"Keysight Technologies,{self.model},123,1.0"
        if command == ":SYST:ERR?":
            return self.error
        return self.replies[command]

    def write(self, command):
        raise AssertionError(f"Unexpected write: {command}")


@pytest.mark.parametrize("model,count", MODELS.items())
def test_model(model,count):
    fake = Fake(model)
    d = Driver(fake)
    assert fake.calls == []
    assert d.channel(count) == count
    assert d.model == model
    with pytest.raises(ValueError):
        d.channel(count+1)
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("ch", [0,-1,1.2,True,"1;*RST","nan"])
def test_invalid_channel(ch):
    with pytest.raises(ValueError):
        Driver(Fake()).channel(ch)


def test_wrong_model():
    fake = Fake("unknown")
    with pytest.raises(ValueError):
        Driver(fake).channel(1)
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("reply", ["nan","inf","9.9e37","1,2",""])
def test_bad_scalar(reply):
    with pytest.raises(ValueError):
        scalar(reply)

@pytest.mark.parametrize("mode,reply", [('VOLT', '2.5'), ('CURR', '0.1')])
def test_measure(mode,reply):
    command = f":MEAS:{mode}? (@1)"
    fake = Fake(replies={':SYST:CHAN:MOD? (@1)': '"N6761A"'} | {command: reply})
    assert Driver(fake).measure(1,mode) == float(reply)
    assert fake.calls[-2:] == [command, ":SYST:ERR?"]


def test_state():
    command = ':OUTP? (@1)'
    fake = Fake(replies={':SYST:CHAN:MOD? (@1)': '"N6761A"'} | {command: "1"})
    assert Driver(fake).output(1) is True
    assert fake.calls[-2:] == [command, ":SYST:ERR?"]


def test_error():
    command = ':MEAS:VOLT? (@1)'
    fake = Fake(replies={':SYST:CHAN:MOD? (@1)': '"N6761A"'} | {command: "2"}, error='-113,"Undefined header"')
    with pytest.raises(RuntimeError):
        Driver(fake).measure(1,"VOLT")


def test_no_remote_activation():
    d = Driver(Fake())
    assert not hasattr(d, "set_output")
    assert not hasattr(d, "set_level")

@pytest.mark.parametrize("mode", ["VOLT","CURR"])
def test_level(mode):
    command = f":{mode}? (@1)"
    fake = Fake(replies={':SYST:CHAN:MOD? (@1)': '"N6761A"'} | {command: "3"})
    assert Driver(fake).level(1,mode) == 3
    assert fake.calls[-2:] == [command, ":SYST:ERR?"]

@pytest.mark.parametrize("reply", ['"NONE"','""','"N6761A,N6762A"','0'])
def test_missing_module(reply):
    fake = Fake(replies={":SYST:CHAN:MOD? (@1)":reply})
    with pytest.raises(ValueError):
        Driver(fake).measure(1,"VOLT")
    assert not any(c.startswith(":MEAS") for c in fake.calls)
