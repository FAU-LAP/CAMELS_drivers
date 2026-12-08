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
MODELS = {'DSOX1202A': 2, 'DSOX1202G': 2, 'DSOX1204A': 4, 'DSOX1204G': 4, 'DSOX2002A': 2, 'DSOX2004A': 4, 'DSOX2012A': 2, 'DSOX2014A': 4, 'DSOX2022A': 2, 'DSOX2024A': 4, 'DSOX3012T': 2, 'DSOX3014T': 4, 'DSOX3022T': 2, 'DSOX3024T': 4, 'DSOX3032T': 2, 'DSOX3034T': 4, 'DSOX3052T': 2, 'DSOX3054T': 4, 'DSOX3102T': 2, 'DSOX3104T': 4, 'DSOX4022A': 2, 'DSOX4024A': 4, 'DSOX4032A': 2, 'DSOX4034A': 4, 'DSOX4052A': 2, 'DSOX4054A': 4, 'DSOX4104A': 4, 'DSOX6002A': 2, 'DSOX6004A': 4, 'MSOX2002A': 2, 'MSOX2004A': 4, 'MSOX2012A': 2, 'MSOX2014A': 4, 'MSOX2022A': 2, 'MSOX2024A': 4, 'MSOX3012T': 2, 'MSOX3014T': 4, 'MSOX3022T': 2, 'MSOX3024T': 4, 'MSOX3032T': 2, 'MSOX3034T': 4, 'MSOX3052T': 2, 'MSOX3054T': 4, 'MSOX3102T': 2, 'MSOX3104T': 4, 'MSOX4022A': 2, 'MSOX4024A': 4, 'MSOX4032A': 2, 'MSOX4034A': 4, 'MSOX4052A': 2, 'MSOX4054A': 4, 'MSOX4104A': 4, 'MSOX4154A': 4, 'MSOX6002A': 2, 'MSOX6004A': 4}

MODES = ("VPP", "FREQ")
class Driver(Instrument):
    def measure(self, ch, mode):
        ch = self.channel(ch)
        mode = choice(mode, MODES)
        value = scalar(self.query(f":MEAS:{mode}? CHAN{ch}"))
        if value < 0 or (mode == "FREQ" and value == 0):
            raise ValueError("Invalid measurement")
        return value
