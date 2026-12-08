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

MODELS = {'DAQ970A': 1, 'DAQ973A': 1}

class Driver(Instrument):
    def input_channel(self, value, mode=None):
        ch = number(value, 101, 320)
        if ch != int(ch):
            raise ValueError("DAQ channel must be an integer")
        slot, port = divmod(int(ch), 100)
        if slot not in (1, 2, 3) or not 1 <= port <= 20:
            raise ValueError("Use a multiplexer channel (101-120, 201-220 or 301-320)")
        self.channel()
        module = self.query(f":SYST:CTYP? {slot}").upper().split(",")
        # Only verified relay-multiplexer model IDs are accepted; no current terminals.
        fields = {field.strip().strip('"') for field in module}
        allowed = {"DAQM901A":20, "DAQM902A":16}
        matches = fields.intersection(allowed)
        if len(matches) != 1 or port > allowed[next(iter(matches))]:
            raise ValueError(f"Unsupported DAQ module or channel: {module!r}, {ch}")
        if mode == "VOLT:AC" and "DAQM901A" not in matches:
            raise ValueError("AC voltage is restricted to DAQM901A in this driver")
        return int(ch)

    def measure(self, channel, mode):
        mode = choice(mode, ("VOLT:DC", "VOLT:AC", "RES", "FREQ"))
        ch = self.input_channel(channel, mode)
        # Explicitly disable additional reading fields before parsing a scalar.
        for command in (":FORM:READ:UNIT OFF", ":FORM:READ:CHAN OFF", ":FORM:READ:TIME OFF", ":FORM:READ:ALAR OFF"):
            self.write(command)
        return scalar(self.query(f":MEAS:{mode}? (@{ch})"))
