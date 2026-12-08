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

MODELS = {'E4981A': 1}

class Driver(Instrument):
    def frequency(self):
        self.channel()
        return scalar(self.query(":SOUR:FREQ?"))

    def set_frequency(self, value):
        value = number(value)
        if value not in (120, 1000, 1000000):
            raise ValueError("Select 120, 1000 or 1000000 Hz (option dependent)")
        self.channel()
        self.write(f":SOUR:FREQ {value:.12g}")

    def measure(self, index):
        if index not in (0, 1):
            raise ValueError("Invalid measurement index")
        self.channel()
        for command in (":FORM:DATA ASC", ":CALC1:COMP OFF", ":CALC1:FORM CP", ":CALC2:FORM D", ":TRIG:SOUR BUS", ":INIT:CONT ON"):
            self.write(command)
        fields = self.query("*TRG").split(",")
        if len(fields) != 3 or float(fields[0]) != 0:
            raise ValueError(f"Invalid capacitance measurement/status: {fields!r}")
        pair = tuple(scalar(field) for field in fields[1:])
        return pair[index]
