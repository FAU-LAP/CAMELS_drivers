"""Experimental SCPI command layer; no hardware I/O at construction."""
import math


def number(value, lower=None, upper=None):
    if isinstance(value, bool):
        raise ValueError("A numeric value is required")
    result = float(value)
    if not math.isfinite(result) or (lower is not None and result < lower) or (upper is not None and result > upper):
        raise ValueError(f"Invalid or out-of-range value: {value!r}")
    return result


def scalar(text):
    result = float(text.strip())
    if not math.isfinite(result) or abs(result) >= 9e36:
        raise ValueError(f"Invalid or overloaded measurement: {text!r}")
    return result


def state(value):
    if str(value).strip().upper() in ("1", "1.0", "ON", "TRUE"):
        return True
    if str(value).strip().upper() in ("0", "0.0", "OFF", "FALSE"):
        return False
    raise ValueError(f"Invalid on/off state: {value!r}")


def choice(value, options):
    value = str(value).strip().upper()
    if value not in options:
        raise ValueError(f"Expected one of {options}, got {value!r}")
    return value


class Instrument:
    def __init__(self, resource):
        self.resource = resource
        self.model = None

    def identify(self):
        reply = self.resource.query("*IDN?").strip()
        fields = reply.split(",")
        if len(fields) < 2 or not fields[0].strip().upper().startswith(("KEYSIGHT", "AGILENT")) or fields[1].strip().upper() not in MODELS:
            raise ValueError(f"Unsupported instrument: {reply!r}")
        self.model = fields[1].strip().upper()
        return reply

    def channel(self, channel=1):
        if self.model is None:
            self.identify()
        value = number(channel)
        if value not in range(1, MODELS[self.model] + 1):
            raise ValueError(f"Channel {channel!r} is unavailable on {self.model}")
        return int(value)

    def error(self):
        return self.resource.query(":SYST:ERR?").strip()

    def check_error(self):
        reply = self.error()
        try:
            code = int(reply.split(",", 1)[0])
        except ValueError as exc:
            raise RuntimeError(f"Malformed SCPI error: {reply!r}") from exc
        if code:
            raise RuntimeError(f"Instrument SCPI error: {reply}")

    def write(self, command):
        self.resource.write(command)
        self.check_error()

    def query(self, command):
        result = self.resource.query(command).strip()
        self.check_error()
        return result

MODELS = {'E4991B': 1}

class Driver(Instrument):
    def _index(self, value):
        value = number(value, 1)
        if value != int(value):
            raise ValueError("Sweep point must be an integer (1-based)")
        return int(value) - 1

    def _frequency_sweep(self):
        self.channel()
        choice(self.query(":SENS1:SWE:TYPE?"), ("LIN", "LOG", "SEGM"))
        self.write(":FORM:DATA ASC")

    def frequency(self, index):
        idx = self._index(index)
        self._frequency_sweep()
        freqs = tuple(scalar(x) for x in self.query(":SENS1:FREQ:DATA?").split(","))
        if idx >= len(freqs):
            raise ValueError("Sweep point is outside the configured frequency array")
        return freqs[idx]

    def measure(self, mode, index):
        mode = choice(mode, ("Z", "R", "X", "CP", "CS", "LS", "Q", "D"))
        idx = self._index(index)
        self._frequency_sweep()
        freqs = tuple(scalar(x) for x in self.query(":SENS1:FREQ:DATA?").split(","))
        if idx >= len(freqs):
            raise ValueError("Sweep point is outside the configured frequency array")
        # The operator owns channel 1, trace 1 and all stimulus/bias settings.
        self.write(":CALC1:PAR1:DEF " + mode)
        self.write(":CALC1:PAR:SEL 1")
        self.write(":TRIG:SOUR BUS")
        self.write(":INIT1:CONT ON")
        self.write(":TRIG:SING")
        if self.query("*OPC?") != "1":
            raise RuntimeError("Sweep did not complete")
        fields = self.query(":CALC1:DATA:FDAT?").split(",")
        if len(fields) != 2 * len(freqs):
            raise ValueError("Trace length does not match frequency array")
        # Scalar parameters have zero in the secondary field.
        if any(scalar(x) != 0 for x in fields[1::2]):
            raise ValueError("Unexpected complex trace data")
        return scalar(fields[2 * idx])
