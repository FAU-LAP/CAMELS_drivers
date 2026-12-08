import pytest
from nomad_camels_driver_keysight_34980a.core import Driver, MODELS, scalar


class Fake:
    def __init__(self, model='34980A', replies=None, error='0,"No error"'):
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

@pytest.mark.parametrize("mode", ["VOLT:DC","VOLT:AC","RES"])
def test_measure(mode):
    command = f":MEAS:{mode}? (@3010)"
    fake = Fake(replies={":SYST:CTYP? 3":'"Agilent Technologies,34921A,123,1.00"',command:"2.5"})
    assert Driver(fake).measure(3010,mode) == 2.5
    assert fake.calls == ["*IDN?", ":SYST:CTYP? 3", ":SYST:ERR?", command, ":SYST:ERR?"]


@pytest.mark.parametrize("address", [0,1000,1041,9001,1001.1,"1001;*RST"])
def test_invalid_address(address):
    fake = Fake()
    with pytest.raises(ValueError):
        Driver(fake).measure(address,"VOLT:DC")
    assert not fake.calls


@pytest.mark.parametrize("module", ["0","34951A","34923A-1W"])
def test_wrong_module(module):
    fake = Fake(replies={":SYST:CTYP? 1":f'"Agilent Technologies,{module},123,1.00"'})
    with pytest.raises(ValueError):
        Driver(fake).measure(1001,"VOLT:DC")
    assert not any(c.startswith(":MEAS") for c in fake.calls)


def test_error():
    fake = Fake(replies={":SYST:CTYP? 1":'"Agilent Technologies,34921A,123,1.00"'}, error='-113,"Undefined header"')
    with pytest.raises(RuntimeError):
        Driver(fake).measure(1001,"VOLT:DC")
