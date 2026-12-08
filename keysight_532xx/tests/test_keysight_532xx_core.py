import pytest
from nomad_camels_driver_keysight_532xx.core import Driver, MODELS, scalar


class Fake:
    def __init__(self, model='53210A', replies=None, error='0,"No error"'):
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

@pytest.mark.parametrize("mode,result", [("FREQ", "1e6"),("PER","1e-6")])
def test_measure(mode,result):
    command = f":MEAS:{mode}? DEF,DEF,(@1)"
    fake = Fake(replies={command:result})
    assert Driver(fake).measure(1,mode) == float(result)
    assert fake.calls == ["*IDN?", command, ":SYST:ERR?"]


def test_error():
    fake = Fake(replies={":MEAS:FREQ? DEF,DEF,(@1)":"2"}, error='-113,"Undefined header"')
    with pytest.raises(RuntimeError):
        Driver(fake).measure(1,"FREQ")


def test_optional_channel_rejected():
    fake = Fake("53210A")
    with pytest.raises(ValueError):
        Driver(fake).measure(2,"FREQ")
