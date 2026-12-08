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

MODELS = {'33509B': 1, '33510B': 2, '33511B': 1, '33512B': 2, '33519B': 1, '33520B': 2, '33521B': 1, '33522B': 2, '33521A': 1, '33522A': 2, '33611A': 1, '33612A': 2, '33621A': 1, '33622A': 2}


class Driver(Instrument):
    def __init__(self, resource):
        super().__init__(resource)
        self.prepared = {}

    def output(self, ch):
        ch = self.channel(ch)
        return state(self.query(f":OUTP{ch}?"))

    def get(self, ch, param):
        ch = self.channel(ch)
        command = {"frequency": "FREQ", "amplitude": "VOLT", "offset": "VOLT:OFFS", "waveform": "FUNC"}[param]
        if param == "amplitude" and self.query(f":SOUR{ch}:VOLT:UNIT?").upper() != "VPP":
            raise RuntimeError("Instrument amplitude unit is not VPP")
        reply = self.query(f":SOUR{ch}:{command}?")
        return reply if param == "waveform" else scalar(reply)

    def set(self, ch, param, value):
        command = {"frequency": "FREQ", "amplitude": "VOLT", "offset": "VOLT:OFFS", "waveform": "FUNC"}[param]
        if param == "waveform":
            value = choice(value, ("SIN", "SQU", "RAMP", "PULS", "TRI"))
        else:
            value = f"{number(value, 1e-6 if param in ('frequency', 'amplitude') else None):.12g}"
        ch = self.channel(ch)
        if param == "waveform" and self.output(ch):
            raise RuntimeError("Disable output before changing waveform")
        if param == "amplitude" and self.query(f":SOUR{ch}:VOLT:UNIT?").upper() != "VPP":
            if self.output(ch):
                raise RuntimeError("Disable output before changing amplitude units")
            self.write(f":SOUR{ch}:VOLT:UNIT VPP")
        self.write(f":SOUR{ch}:{command} {value}")
        if param == "waveform":
            self.prepared[ch] = {"waveform"}
        else:
            self.prepared.setdefault(ch, set()).add(param)

    def load(self, ch):
        ch = self.channel(ch)
        reply = self.query(f":OUTP{ch}:LOAD?")
        if reply.upper() in ("INF", "INFINITY") or float(reply) >= 9e36:
            return "INF"
        return str(float(reply))

    def set_load(self, ch, value):
        if str(value).upper() != "INF":
            value = f"{number(value, 1):.12g}"
        else:
            value = "INF"
        ch = self.channel(ch)
        if self.output(ch):
            raise RuntimeError("Disable output before changing load")
        self.write(f":OUTP{ch}:LOAD {value}")
        configured = self.prepared.setdefault(ch, set())
        configured.difference_update({"amplitude", "offset"})
        configured.add("load")

    def set_output(self, ch, value):
        enabled = state(value)
        ch = self.channel(ch)
        if enabled and not {"waveform", "frequency", "amplitude", "offset", "load"}.issubset(self.prepared.get(ch, set())):
            raise RuntimeError("Explicitly configure waveform, frequency, amplitude, offset and load before enabling")
        self.write(f":OUTP{ch} {int(enabled)}")
