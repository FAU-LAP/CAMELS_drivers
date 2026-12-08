import pytest
from nomad_camels_driver_keysight_b220x.core import Driver, MODELS, scalar, ERROR_QUERY


class Fake:
    def __init__(self, model='B2200A', replies=None, error='0,"No error"'):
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
    fake = Fake(replies={':ROUT:CLOS? (@10101)': '1'})
    assert Driver(fake).closed(10101) == True
    assert fake.calls == ["*IDN?", ':ROUT:CLOS? (@10101)', ERROR_QUERY]


def test_query_1():
    fake = Fake(replies={':ROUT:CLOS? (@10101)': '0'})
    assert Driver(fake).closed(10101) == False
    assert fake.calls == ["*IDN?", ':ROUT:CLOS? (@10101)', ERROR_QUERY]


def test_wrong_model():
    fake = Fake(model="UNKNOWN", replies={':ROUT:CLOS? (@10101)': '1'})
    with pytest.raises(ValueError):
        Driver(fake).closed(10101)
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("error", ['-113,"Undefined header"', 'bad error'])
def test_error(error):
    fake = Fake(replies={':ROUT:CLOS? (@10101)': '1'}, error=error)
    with pytest.raises(RuntimeError):
        Driver(fake).closed(10101)


@pytest.mark.parametrize("address",[0,10100,11501,10113,50101,10101.5,"10101;*RST",True])
def test_invalid_crosspoint(address):
    fake = Fake()
    with pytest.raises(ValueError):
        Driver(fake).closed(address)
    assert all(c == "*IDN?" for c in fake.calls)
