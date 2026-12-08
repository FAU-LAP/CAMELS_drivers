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
        if len(fields) < 2 or not fields[0].strip().upper().startswith(("KEYSIGHT", "AGILENT")) or fields[1].strip().upper().replace("-", "") not in MODELS:
            raise ValueError(f"Unsupported instrument: {reply!r}")
        self.model = fields[1].strip().upper().replace("-", "")
        return reply

    def channel(self, channel=1):
        if self.model is None:
            self.identify()
        value = number(channel)
        if value not in range(1, MODELS[self.model] + 1):
            raise ValueError(f"Channel {channel!r} is unavailable on {self.model}")
        return int(value)

    def error(self):
        if self.model is None:
            self.identify()
        return self.resource.query(ERROR_QUERY).strip()

    def check_error(self):
        reply = self.error()
        try:
            code = int(reply.split(",", 1)[0])
        except ValueError as exc:
            raise RuntimeError(f"Malformed SCPI error: {reply!r}") from exc
        if code:
            raise RuntimeError(f"Instrument SCPI error: {reply}")

    def query(self, command):
        if self.model is None:
            self.identify()
        result = self.resource.query(command).strip()
        self.check_error()
        return result

ERROR_QUERY = ':SYST:ERR?'
MODELS = {'UXR0104A': 4, 'UXR0104B': 4, 'UXR0134A': 4, 'UXR0134B': 4, 'UXR0164A': 4, 'UXR0164B': 4, 'UXR0204A': 4, 'UXR0204B': 4, 'UXR0254A': 4, 'UXR0254B': 4, 'UXR0334A': 4, 'UXR0334B': 4, 'UXR0404A': 4, 'UXR0404B': 4, 'UXR0402A': 2, 'UXR0402B': 2, 'UXR0504A': 4, 'UXR0504B': 4, 'UXR0502A': 2, 'UXR0502B': 2, 'UXR0594A': 4, 'UXR0594B': 4, 'UXR0592A': 2, 'UXR0592B': 2, 'UXR0704A': 4, 'UXR0704B': 4, 'UXR0702A': 2, 'UXR0702B': 2}

MODES = ("VPP",)
class Driver(Instrument):
    def measure(self, ch, mode):
        ch = self.channel(ch)
        mode = choice(mode, MODES)
        value = scalar(self.query(f":MEAS:{mode}? CHAN{ch}"))
        if value < 0 or (mode == "FREQ" and value == 0):
            raise ValueError("Invalid measurement")
        return value
