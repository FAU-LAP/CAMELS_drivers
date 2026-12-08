import pytest
from nomad_camels_driver_keysight_infiniivision.core import Driver, MODELS, scalar, ERROR_QUERY


class Fake:
    def __init__(self, model='DSOX1202A', replies=None, error='0,"No error"'):
        self.model = model
        self.replies = replies or {}
        self.error = error
        self.calls = []

    def query(self, command):
        self.calls.append(command)
        if command == "*IDN?":
            return f"Keysight Technologies,{self.model},123,1.0"
        if command == ERROR_QUERY:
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


@pytest.mark.parametrize("reply", ["nan","inf","9.9e37","1,2",""])
def test_bad_scalar(reply):
    with pytest.raises(ValueError):
        scalar(reply)


def test_query_0():
    fake = Fake(replies={':MEAS:VPP? CHAN1': '2.5'})
    assert Driver(fake).measure(1,"VPP") == 2.5
    assert fake.calls == ["*IDN?", ':MEAS:VPP? CHAN1', ERROR_QUERY]


def test_query_1():
    fake = Fake(replies={':MEAS:FREQ? CHAN1': '1000'})
    assert Driver(fake).measure(1,"FREQ") == 1000.0
    assert fake.calls == ["*IDN?", ':MEAS:FREQ? CHAN1', ERROR_QUERY]


def test_wrong_model():
    fake = Fake(model="UNKNOWN", replies={':MEAS:VPP? CHAN1': '2.5'})
    with pytest.raises(ValueError):
        Driver(fake).measure(1,"VPP")
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("error", ['-113,"Undefined header"', 'bad error'])
def test_error(error):
    fake = Fake(replies={':MEAS:VPP? CHAN1': '2.5'}, error=error)
    with pytest.raises(RuntimeError):
        Driver(fake).measure(1,"VPP")



def test_bad_mode():
    fake = Fake()
    with pytest.raises(ValueError):
        Driver(fake).measure(1,"VOLT;*RST")
    assert all(c == "*IDN?" for c in fake.calls)
