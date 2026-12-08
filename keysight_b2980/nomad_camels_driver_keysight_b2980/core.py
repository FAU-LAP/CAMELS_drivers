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

MODELS = {'B2981A': 1, 'B2981B': 1, 'B2981C': 1, 'B2983A': 1, 'B2983B': 1, 'B2983C': 1, 'B2985A': 1, 'B2985B': 1, 'B2985C': 1, 'B2987A': 1, 'B2987B': 1, 'B2987C': 1}


class Driver(Instrument):
    def input_state(self):
        self.channel()
        return state(self.query(":INP?"))

    def set_input(self, value):
        enabled = state(value)
        self.channel()
        self.write(f":INP {int(enabled)}")

    def measure(self, mode):
        mode = choice(mode, ("CURR", "CHAR", "VOLT"))
        self.channel()
        if mode in ("CHAR", "VOLT") and not self.model.startswith(("B2985", "B2987")):
            raise ValueError(f"{mode} not supported on {self.model}")
        if mode in ("CURR", "CHAR") and not self.input_state():
            raise RuntimeError("Enable the measurement input explicitly first")
        self.write(":FORM:DATA ASC")
        self.write(f":FORM:ELEM:SENS {mode}")
        return scalar(self.query(f":MEAS:{mode}?"))
