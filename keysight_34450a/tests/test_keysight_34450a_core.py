import pytest
from nomad_camels_driver_keysight_34450a.core import Driver, MODELS, scalar, ERROR_QUERY


class Fake:
    def __init__(self, model='34450A', replies=None, error='0,"No error"'):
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
    fake = Fake(replies={':MEAS:PRIM:VOLT:DC?': '-0.125'})
    assert Driver(fake).measure('VOLT:DC') == -0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:VOLT:DC?', ERROR_QUERY]


def test_query_1():
    fake = Fake(replies={':MEAS:PRIM:VOLT:AC?': '0.125'})
    assert Driver(fake).measure('VOLT:AC') == 0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:VOLT:AC?', ERROR_QUERY]


def test_query_2():
    fake = Fake(replies={':MEAS:PRIM:CURR:DC?': '0.125'})
    assert Driver(fake).measure('CURR:DC') == 0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:CURR:DC?', ERROR_QUERY]


def test_query_3():
    fake = Fake(replies={':MEAS:PRIM:CURR:AC?': '0.125'})
    assert Driver(fake).measure('CURR:AC') == 0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:CURR:AC?', ERROR_QUERY]


def test_query_4():
    fake = Fake(replies={':MEAS:PRIM:RES?': '0.125'})
    assert Driver(fake).measure('RES') == 0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:RES?', ERROR_QUERY]


def test_query_5():
    fake = Fake(replies={':MEAS:PRIM:FRES?': '0.125'})
    assert Driver(fake).measure('FRES') == 0.125
    assert fake.calls == ["*IDN?", ':MEAS:PRIM:FRES?', ERROR_QUERY]


def test_wrong_model():
    fake = Fake(model="UNKNOWN", replies={':MEAS:PRIM:VOLT:DC?': '-0.125'})
    with pytest.raises(ValueError):
        Driver(fake).measure('VOLT:DC')
    assert fake.calls == ["*IDN?"]


@pytest.mark.parametrize("error", ['-113,"Undefined header"', 'bad error'])
def test_error(error):
    fake = Fake(replies={':MEAS:PRIM:VOLT:DC?': '-0.125'}, error=error)
    with pytest.raises(RuntimeError):
        Driver(fake).measure('VOLT:DC')



def test_bad_mode():
    fake = Fake()
    with pytest.raises(ValueError):
        Driver(fake).measure("VOLT;*RST")
    assert all(c == "*IDN?" for c in fake.calls)
