"""Experimental SCPI command layer; no hardware I/O at construction."""
import math
import time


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

MODELS = {'E4982A': 1}

class Driver(Instrument):
    def point(self):
        self.channel()
        return scalar(self.query(":SOUR:LIST:POIN?"))

    def set_point(self, value):
        value = number(value, 1, 201)
        if value != int(value):
            raise ValueError("Point must be an integer")
        self.channel()
        self.write(":SOUR:LIST:STAT OFF")
        self.write(f":SOUR:LIST:POIN {int(value)}")

    def measure(self, mode):
        mode = choice(mode, ("Z", "TZD", "RS", "X", "CP", "CS", "LS", "Q", "D"))
        self.channel()
        # Parameter 1 is enabled; optional fields after it are ignored.
        for command in (":SOUR:LIST:STAT OFF", ":FORM:DATA ASC", ":DISP:TEXT1:CALC1 ON", f":CALC:PAR1:FORM {mode}", ":TRIG:SOUR BUS", ":INIT:CONT ON"):
            self.write(command)
        deadline = time.monotonic() + 10
        while not (int(self.query(":STAT:OPER:COND?")) & 32):
            if time.monotonic() >= deadline:
                raise TimeoutError("Instrument did not enter trigger-wait state")
            time.sleep(0.05)
        fields = self.query("*TRG").split(",")
        if len(fields) < 2 or float(fields[0]) != 0:
            raise ValueError(f"Invalid RF LCR measurement/status: {fields!r}")
        return scalar(fields[1])
