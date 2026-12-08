import pytest
from nomad_camels_driver_keysight_truevolt.truevolt_core import Truevolt, InstrumentError, MODELS, MODES

class FakeVisa:
    def __init__(self, model='34461A', reading='1.25', errors=None):
        self.model, self.reading = model, reading
        self.errors = iter(errors or [])
        self.calls = []
    def write(self, cmd):
        self.calls.append(('write', cmd))
    def query(self, cmd):
        self.calls.append(('query', cmd))
        if cmd == '*IDN?': return f'Keysight Technologies,{self.model},TEST,1.0'
        if cmd == 'SYST:ERR?': return next(self.errors, '0,"No error"')
        if cmd == 'READ?': return self.reading
        raise AssertionError(cmd)

@pytest.mark.parametrize('model', sorted(MODELS))
@pytest.mark.parametrize('mode', MODES)
def test_modes(model, mode):
    visa = FakeVisa(model)
    meter = Truevolt(visa)
    assert meter.measure(mode) == 1.25
    assert visa.calls == [('query','*IDN?'),('query','SYST:ERR?'),
        ('write', 'CONF:'+MODES[mode][0]), ('write','TRIG:SOUR IMM'),
        ('write','TRIG:DEL:AUTO ON'),('write','TRIG:COUN 1'),
        ('write','SAMP:COUN 1'),('query','SYST:ERR?'),('query','READ?'),('query','SYST:ERR?')]

@pytest.mark.parametrize('mode', ['voltage_dc','current_dc','resistance','resistance_4wire'])
def test_nplc_once(mode):
    visa = FakeVisa(); meter = Truevolt(visa)
    meter.measure(mode, nplc=1)
    assert [c for c in visa.calls if 'NPLC' in c[1]] == [('write',MODES[mode][0]+':NPLC 1')]

@pytest.mark.parametrize('model,mode,nplc', [('34461A','voltage_ac',1),('34461A','current_ac',1),('34461A','voltage_dc',0.06),('34470A','voltage_dc',0.001),('34470A','voltage_dc',True)])
def test_invalid_settings(model, mode, nplc):
    visa = FakeVisa(model); meter = Truevolt(visa)
    with pytest.raises(ValueError): meter.measure(mode,nplc=nplc)
    assert visa.calls == [('query','*IDN?')]

@pytest.mark.parametrize('model',['34465A','34470A'])
def test_advanced_nplc(model):
    assert Truevolt(FakeVisa(model)).measure('voltage_dc',nplc=0.06) == 1.25

@pytest.mark.parametrize('reading',['9.9E37','-9.9E37','NaN','inf','1,2','bad'])
def test_bad_reading(reading):
    with pytest.raises(InstrumentError): Truevolt(FakeVisa(reading=reading)).measure('voltage_dc')

def test_unsupported_model():
    with pytest.raises(InstrumentError): Truevolt(FakeVisa('34401A'))

@pytest.mark.parametrize('errors', [['-113,"Undefined header"'],['0,"No error"','-113,"Undefined header"']])
def test_error_prevents_read(errors):
    visa = FakeVisa(errors=errors)
    with pytest.raises(InstrumentError): Truevolt(visa).measure('voltage_dc')
    assert ('query','READ?') not in visa.calls

def test_error_after_read():
    visa = FakeVisa(errors=['0,"No error"','0,"No error"','-230,"Data corrupt"'])
    with pytest.raises(InstrumentError): Truevolt(visa).measure('voltage_dc')

@pytest.mark.parametrize('mode,command', [
    ('frequency', 'FREQ'), ('period', 'PER'), ('capacitance', 'CAP'),
])
def test_additional_commands(mode, command):
    visa = FakeVisa()
    meter = Truevolt(visa)
    assert meter.measure(mode) == 1.25
    assert ('write', 'CONF:' + command) in visa.calls
    assert not any('NPLC' in cmd for _, cmd in visa.calls)
    with pytest.raises(ValueError):
        meter.measure(mode, nplc=1)


def test_repeat_reconfigures():
    visa = FakeVisa()
    meter = Truevolt(visa)
    meter.measure('voltage_dc', nplc=1)
    meter.measure('voltage_dc', nplc=10)
    assert visa.calls.count(('write', 'CONF:VOLT:DC')) == 2
    assert ('write', 'VOLT:DC:NPLC 10') in visa.calls


def test_bad_error_response():
    with pytest.raises(InstrumentError, match='Malformed'):
        Truevolt(FakeVisa(errors=['not a response'])).measure('voltage_dc')
