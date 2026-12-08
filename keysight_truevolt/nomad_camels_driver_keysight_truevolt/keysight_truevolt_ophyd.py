"""CAMELS/Ophyd adapter for the Keysight Truevolt multimeter family."""
from threading import RLock

from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import (
    Custom_Function_Signal,
    Custom_Function_SignalRO,
)

from .truevolt_core import MODES, NPLC_MODES, Truevolt

# Preserve the legacy 34401A channel names for the shared functions.
CHANNEL_MODES = {
    "measure_voltage_DC": "voltage_dc",
    "measure_voltage_AC": "voltage_ac",
    "measure_current_DC": "current_dc",
    "measure_current_AC": "current_ac",
    "measure_resistance": "resistance",
    "measure_resistance_4wire": "resistance_4wire",
    "measure_frequency": "frequency",
    "measure_period": "period",
    "measure_capacitance": "capacitance",
}


def measurement_component(name, description):
    return Cpt(
        Custom_Function_SignalRO,
        name=name,
        metadata={"units": MODES[CHANNEL_MODES[name]][1], "description": description},
    )


class Keysight_Truevolt(VISA_Device):
    measure_voltage_DC = measurement_component("measure_voltage_DC", "DC voltage.")
    measure_voltage_AC = measurement_component("measure_voltage_AC", "AC RMS voltage.")
    measure_current_DC = measurement_component("measure_current_DC", "DC current.")
    measure_current_AC = measurement_component("measure_current_AC", "AC RMS current.")
    measure_resistance = measurement_component("measure_resistance", "Two-wire resistance.")
    measure_resistance_4wire = measurement_component("measure_resistance_4wire", "Four-wire resistance.")
    measure_frequency = measurement_component("measure_frequency", "Frequency of input signal.")
    measure_period = measurement_component("measure_period", "Period of input signal.")
    measure_capacitance = measurement_component("measure_capacitance", "Capacitance.")

    device_ID = Cpt(
        Custom_Function_SignalRO, name="device_ID", value="", kind="config",
        metadata={"description": "Instrument identification (*IDN?)."},
    )
    error = Cpt(
        Custom_Function_SignalRO, name="error", value="",
        metadata={"description": "Read and remove the oldest SCPI error from the queue."},
    )
    nPLC = Cpt(
        Custom_Function_Signal, name="nPLC", kind="config", value="1",
        metadata={"description": "Integration time in power-line cycles (DC and resistance only)."},
    )

    def __init__(
        self, prefix="", *, name, kind=None, read_attrs=None,
        configuration_attrs=None, parent=None, resource_name="",
        read_termination="\n", write_termination="\n", baud_rate=9600,
        timeout=20000, **kwargs,
    ):
        self._transaction_lock = RLock()
        self._meter = None
        super().__init__(
            prefix=prefix, name=name, kind=kind, read_attrs=read_attrs,
            configuration_attrs=configuration_attrs, parent=parent,
            resource_name=resource_name, read_termination=read_termination,
            write_termination=write_termination, baud_rate=baud_rate,
            timeout=timeout, **kwargs,
        )
        # Do not query hardware during driver discovery or GUI construction.
        for channel, mode in CHANNEL_MODES.items():
            getattr(self, channel).read_function = lambda mode=mode: self.do_measurement(mode)
        self.device_ID.read_function = lambda: self._query("*IDN?")
        self.error.read_function = lambda: self._query("SYST:ERR?")

    def _query(self, command):
        with self._transaction_lock:
            return self.visa_instrument.query(command).strip()

    def do_measurement(self, mode):
        with self._transaction_lock:
            resource = self.visa_instrument
            if self._meter is None or self._meter.resource is not resource:
                self._meter = Truevolt(resource)
            nplc = float(self.nPLC.get()) if MODES[mode][0] in NPLC_MODES else None
            return self._meter.measure(mode, nplc=nplc)
