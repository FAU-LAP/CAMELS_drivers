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

import re

MODELS = {'N6700A': 4, 'N6700B': 4, 'N6700C': 4, 'N6701A': 4, 'N6701C': 4, 'N6702A': 4, 'N6702C': 4}
CHANNEL_LIST = True
STATE_COMMAND = 'OUTP'
MEASURE_MODES = ('VOLT', 'CURR')

class Driver(Instrument):
    """Scalar monitoring. No remote output/input activation or setpoint writes."""
    def suffix(self, ch):
        ch = self.channel(ch)
        return f" (@{ch})" if CHANNEL_LIST else ""

    def measure(self, ch, mode):
        mode = choice(mode, MEASURE_MODES)
        return scalar(self.query(f":MEAS:{mode}?{self.suffix(ch)}"))

    def level(self, ch, mode):
        mode = choice(mode, ("VOLT", "CURR"))
        return scalar(self.query(f":{mode}?{self.suffix(ch)}"))

    def output(self, ch):
        return state(self.query(f":{STATE_COMMAND}?{self.suffix(ch)}"))

    def module(self, ch):
        ch = self.channel(ch)
        reply = self.query(f":SYST:CHAN:MOD? (@{ch})").strip('"').strip().upper()
        # Reject empty slots and multi-channel or malformed replies.
        if not re.fullmatch(r"N[0-9]{4}[A-Z]", reply):
            raise ValueError(f"Unsupported or missing module in channel {ch}: {reply!r}")
        return reply

    def suffix(self, ch):
        ch = self.channel(ch)
        self.module(ch)
        return f" (@{ch})"
