import pytest
from nomad_camels_driver_keysight_b1500.core import Driver, MODELS, scalar, ERROR_QUERY


class Fake:
    def __init__(self, model='B1500A', replies=None, error='0,"No error"'):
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
    fake = Fake(replies={'UNT? 0': 'B1517A,1.0;0,0'})
    assert Driver(fake).inventory() == 'B1517A,1.0;0,0'
    assert fake.calls == ["*IDN?", 'UNT? 0', ERROR_QUERY]


def test_wrong_model():
    fake = Fake(model="UNKNOWN", replies={'UNT? 0': 'B1517A,1.0;0,0'})
    with pytest.raises(ValueError):
        Driver(fake).inventory()
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("error", ['-113,"Undefined header"', 'bad error'])
def test_error(error):
    fake = Fake(replies={'UNT? 0': 'B1517A,1.0;0,0'}, error=error)
    with pytest.raises(RuntimeError):
        Driver(fake).inventory()


def test_bad_inventory():
    fake = Fake(replies={"UNT? 0": "invalid"})
    with pytest.raises(ValueError):
        Driver(fake).inventory()
