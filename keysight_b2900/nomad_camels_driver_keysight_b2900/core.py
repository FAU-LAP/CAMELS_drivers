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

MODELS = {'B2901A': 1, 'B2901B': 1, 'B2901C': 1, 'B2902A': 2, 'B2902B': 2, 'B2902C': 2, 'B2911A': 1, 'B2911B': 1, 'B2911C': 1, 'B2912A': 2, 'B2912B': 2, 'B2912C': 2, 'B2901BL': 1, 'B2901CL': 1, 'B2910BL': 1, 'B2910CL': 1}


class Driver(Instrument):
    """DC-only source control. Source configuration and output enabling are explicit."""
    def __init__(self, resource):
        super().__init__(resource)
        self.prepared = {}

    def output(self, ch):
        ch = self.channel(ch)
        return state(self.query(f":OUTP{ch}?"))

    def mode(self, ch):
        ch = self.channel(ch)
        return choice(self.query(f":SOUR{ch}:FUNC:MODE?"), ("VOLT", "CURR"))

    def set_mode(self, ch, value):
        mode = choice(value, ("VOLT", "CURR"))
        ch = self.channel(ch)
        if self.output(ch):
            raise RuntimeError("Disable output before changing source mode")
        self.prepared.pop(ch, None)
        self.write(f":SOUR{ch}:FUNC:MODE {mode}")
        self.write(f":SOUR{ch}:{mode}:MODE FIX")
        self.write(f":SOUR{ch}:FUNC:SHAP DC")
        self.prepared[ch] = {"mode": mode}

    def set_level(self, ch, mode, value):
        value = number(value)
        ch = self.channel(ch)
        if self.mode(ch) != mode:
            raise RuntimeError("Select the matching source mode first")
        if self.prepared.get(ch, {}).get("mode") != mode:
            raise RuntimeError("Explicitly configure DC source mode first")
        self.write(f":SOUR{ch}:{mode} {value:.12g}")
        self.prepared[ch]["level"] = value

    def level(self, ch, mode):
        ch = self.channel(ch)
        return scalar(self.query(f":SOUR{ch}:{mode}?"))

    def compliance(self, ch, mode):
        ch = self.channel(ch)
        return scalar(self.query(f":SENS{ch}:{mode}:PROT?"))

    def set_compliance(self, ch, mode, value):
        value = number(value, 1e-15)
        ch = self.channel(ch)
        active = self.mode(ch)
        if active == mode or self.prepared.get(ch, {}).get("mode") != active:
            raise RuntimeError("Configure the opposite source mode before setting compliance")
        if self.output(ch):
            raise RuntimeError("Disable output before changing compliance")
        self.write(f":SENS{ch}:{mode}:PROT {value:.12g}")
        self.prepared[ch]["compliance"] = value

    def set_output(self, ch, value):
        enabled = state(value)
        ch = self.channel(ch)
        if enabled:
            config = self.prepared.get(ch, {})
            if not {"mode", "level", "compliance"}.issubset(config) or config["mode"] != self.mode(ch):
                raise RuntimeError("Explicitly set mode, level, and opposite compliance before enabling")
            mode = config["mode"]
            opposite = "CURR" if mode == "VOLT" else "VOLT"
            if self.query(f":SOUR{ch}:FUNC:SHAP?").upper() != "DC" or self.query(f":SOUR{ch}:{mode}:MODE?").upper() != "FIX":
                raise RuntimeError("Instrument is not configured for fixed DC output")
            if not math.isclose(self.level(ch, mode), config["level"], rel_tol=1e-6, abs_tol=1e-15):
                raise RuntimeError("Source level readback differs from requested value")
            if not math.isclose(self.compliance(ch, opposite), config["compliance"], rel_tol=1e-6, abs_tol=1e-15):
                raise RuntimeError("Compliance readback differs from requested value")
            self.check_error()
        self.write(f":OUTP{ch} {int(enabled)}")

    def measure(self, ch, mode):
        mode = choice(mode, ("VOLT", "CURR"))
        ch = self.channel(ch)
        self.write(":FORM:DATA ASC")
        self.write(f":FORM:ELEM:SENS {mode}")
        return scalar(self.query(f":MEAS:{mode}? (@{ch})"))
