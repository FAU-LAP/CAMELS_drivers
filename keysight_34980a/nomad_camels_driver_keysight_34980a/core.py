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

MODELS = {'34980A': 8}

class Driver(Instrument):
    """Restricted to two-wire measurements on standard 34921A analog channels."""
    def module(self, slot):
        slot = self.channel(slot)
        response = self.query(f":SYST:CTYP? {slot}").strip('"')
        fields = response.split(",")
        if len(fields) != 4 or fields[1].strip().upper() != "34921A":
            raise ValueError(f"Slot {slot} does not contain a supported 34921A: {response!r}")
        return fields[1].strip().upper()

    def address(self, address):
        value = number(address)
        if not value.is_integer():
            raise ValueError("A whole four-digit channel address is required")
        slot, channel = divmod(int(value), 1000)
        if slot not in range(1, 9) or channel not in range(1, 41):
            raise ValueError("Expected slot 1–8 and analog channel 01–40")
        self.module(slot)
        return int(value)

    def measure(self, address, mode):
        mode = choice(mode, ("VOLT:DC", "VOLT:AC", "RES"))
        address = self.address(address)
        return scalar(self.query(f":MEAS:{mode}? (@{address})"))
