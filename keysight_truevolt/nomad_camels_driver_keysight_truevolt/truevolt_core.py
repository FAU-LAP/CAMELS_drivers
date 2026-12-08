"""Truevolt scalar measurement core; no CAMELS or VISA imports required."""
from dataclasses import dataclass
from math import isfinite
from threading import RLock

MODELS = frozenset({'34460A', '34461A', '34465A', '34470A'})
BASE_NPLC = frozenset({0.02, 0.2, 1, 10, 100})
ADVANCED = frozenset({'34465A', '34470A'})
NPLC_MODES = frozenset({'VOLT:DC', 'CURR:DC', 'RES', 'FRES'})
MODES = {
    'voltage_dc': ('VOLT:DC', 'V'), 'voltage_ac': ('VOLT:AC', 'V'),
    'current_dc': ('CURR:DC', 'A'), 'current_ac': ('CURR:AC', 'A'),
    'resistance': ('RES', 'ohm'), 'resistance_4wire': ('FRES', 'ohm'),
    'frequency': ('FREQ', 'Hz'), 'period': ('PER', 's'),
    'capacitance': ('CAP', 'F'),
}

class InstrumentError(RuntimeError):
    pass

@dataclass(frozen=True)
class Identity:
    manufacturer: str
    model: str
    serial: str
    firmware: str

class Truevolt:
    """Use a caller-owned VISA-like resource with write() and query().

    Callers must configure VISA termination and a sufficient timeout, and
    must not share the resource with independent concurrent controllers.
    No reset or calibration is performed. Configuration changes persist.
    """
    def __init__(self, resource):
        self.resource = resource
        self._lock = RLock()
        fields = [x.strip() for x in resource.query('*IDN?').strip().split(',')]
        if len(fields) != 4:
            raise InstrumentError('Invalid instrument identification')
        self.identity = Identity(fields[0], fields[1].upper(), fields[2], fields[3])
        if self.identity.model not in MODELS or not any(
            brand in self.identity.manufacturer.upper() for brand in ('KEYSIGHT', 'AGILENT')
        ):
            raise InstrumentError(f'Unsupported instrument: {self.identity}')

    def _check_error(self):
        response = self.resource.query('SYST:ERR?').strip()
        try:
            code = int(response.split(',', 1)[0])
        except ValueError as exc:
            raise InstrumentError(f'Malformed error response: {response}') from exc
        if code:
            raise InstrumentError(f'Instrument error: {response}')

    def measure(self, mode, *, nplc=None):
        """One immediate-trigger reading, in the unit listed in MODES.

        Autorange and other settings use CONFigure defaults. nplc=None
        retains the CONFigure default. Advanced DIG settings are deferred.
        An overload is reported as an exception rather than a numeric value.
        """
        if mode not in MODES:
            raise ValueError(f'Unsupported measurement mode: {mode}')
        function, _ = MODES[mode]
        if nplc is not None:
            allowed = BASE_NPLC | ({0.06} if self.identity.model in ADVANCED else set())
            if function not in NPLC_MODES or isinstance(nplc, bool) or nplc not in allowed:
                raise ValueError(f'Unsupported NPLC for {mode} on {self.identity.model}: {nplc}')
        with self._lock:
            # Surface queued errors rather than silently discarding them.
            self._check_error()
            self.resource.write(f'CONF:{function}')
            if nplc is not None:
                self.resource.write(f'{function}:NPLC {nplc:g}')
            self.resource.write('TRIG:SOUR IMM')
            self.resource.write('TRIG:DEL:AUTO ON')
            self.resource.write('TRIG:COUN 1')
            self.resource.write('SAMP:COUN 1')
            self._check_error()
            raw = self.resource.query('READ?').strip()
            self._check_error()
            try:
                result = float(raw)
            except ValueError as exc:
                raise InstrumentError(f'Expected one numeric reading: {raw!r}') from exc
            if not isfinite(result) or abs(result) >= 9.9e37:
                raise InstrumentError(f'Invalid or overload reading: {raw}')
            return result
