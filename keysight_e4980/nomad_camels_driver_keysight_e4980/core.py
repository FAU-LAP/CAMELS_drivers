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
        if len(fields) < 2 or not any(x in fields[0].upper() for x in ("KEYSIGHT", "AGILENT")) or fields[1].strip().upper() not in MODELS:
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

MODELS = {'E4980A': 1, 'E4980AL': 1}


class Driver(Instrument):
    def check_bias(self):
        self.channel()
        if state(self.query(":BIAS:STAT?")):
            raise RuntimeError("Disable DC bias on the instrument before using this driver")

    def frequency(self):
        self.channel()
        return scalar(self.query(":FREQ:CW?"))

    def set_frequency(self, value):
        value = number(value, 20, 2e6)
        self.check_bias()
        self.write(f":FREQ:CW {value:.12g}")

    def amplitude(self):
        self.channel()
        return scalar(self.query(":VOLT:LEV?"))

    def set_amplitude(self, value):
        value = number(value, 0.005, 2)
        self.check_bias()
        self.write(f":VOLT:LEV {value:.12g}")

    def measure(self, mode, index):
        mode = choice(mode, ("CPD", "CSD", "RX"))
        if index not in (0, 1):
            raise ValueError("Invalid measurement index")
        self.check_bias()
        for command in (":ABOR", ":INIT:CONT OFF", ":FORM:DATA ASC", ":COMP:STAT OFF", f":FUNC:IMP:TYPE {mode}", ":TRIG:SOUR BUS", ":INIT:IMM", ":TRIG:IMM"):
            self.write(command)
        fields = self.query(":FETC?").split(",")
        if len(fields) != 3 or float(fields[2]) != 0:
            raise ValueError(f"Invalid LCR measurement/status: {fields!r}")
        pair = tuple(scalar(field) for field in fields[:2])
        return pair[index]
