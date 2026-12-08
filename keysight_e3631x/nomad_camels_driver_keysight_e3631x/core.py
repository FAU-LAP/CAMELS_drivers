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

MODELS = {'E36311A': 3, 'E36312A': 3, 'E36313A': 3}

class Driver(Instrument):
    """Setpoint programming with all outputs off. No remote output-on in v0.1.0."""
    def output(self, ch):
        ch = self.channel(ch)
        return state(self.query(f":OUTP? (@{ch})"))

    def set_output(self, ch, value):
        self.channel(ch)
        if state(value):
            raise RuntimeError("Remote output enable deferred until hardware validation")
        # Explicit global shutdown; avoids assumptions about coupled outputs.
        self.write(":OUTP OFF,(@1:3)")

    def level(self, ch, mode):
        ch = self.channel(ch)
        mode = choice(mode, ("VOLT", "CURR"))
        return scalar(self.query(f":{mode}? (@{ch})"))

    def set_level(self, ch, mode, value):
        mode = choice(mode, ("VOLT", "CURR"))
        ch = self.channel(ch)
        if mode == "VOLT":
            bounds = (-25, 0) if self.model == "E36311A" and ch == 3 else (0, 6 if ch == 1 else 25)
        else:
            bounds = (0, (10 if ch == 1 else 2) if self.model == "E36313A" else (5 if ch == 1 else 1))
        value = number(value, *bounds)
        if any(self.output(i) for i in (1, 2, 3)):
            raise RuntimeError("Turn all outputs off before setting levels")
        self.write(f":{mode} {value:.12g},(@{ch})")

    def measure(self, ch, mode):
        ch = self.channel(ch)
        mode = choice(mode, ("VOLT", "CURR"))
        return scalar(self.query(f":MEAS:{mode}? (@{ch})"))
