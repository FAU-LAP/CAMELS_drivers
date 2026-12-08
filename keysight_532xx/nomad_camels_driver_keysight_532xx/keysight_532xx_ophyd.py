"""CAMELS adapter; instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_532xx(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", kind="config", metadata={"description": "Read and remove oldest SCPI error."})
    channel = Cpt(Custom_Function_Signal, name="channel", value='1', kind="config", metadata={"description": "Local channel selection; validated before measurement."})
    frequency = Cpt(Custom_Function_SignalRO, name='frequency', value=0.0, metadata={"units": 'Hz', "description": 'Frequency with default expected value and resolution'})
    period = Cpt(Custom_Function_SignalRO, name='period', value=0.0, metadata={"units": 's', "description": 'Period with default expected value and resolution'})

    def __init__(self, prefix="", *, name, kind=None, read_attrs=None,
                 configuration_attrs=None, parent=None, resource_name="",
                 read_termination="\n", write_termination="\n", baud_rate=9600,
                 timeout=20000, **kwargs):
        self._lock = RLock()
        self._core = None
        super().__init__(prefix=prefix, name=name, kind=kind, read_attrs=read_attrs,
                         configuration_attrs=configuration_attrs, parent=parent,
                         resource_name=resource_name, read_termination=read_termination,
                         write_termination=write_termination, baud_rate=baud_rate,
                         timeout=timeout, **kwargs)
        self.device_ID.read_function = lambda: self._call(lambda core, ch: core.identify())
        self.error.read_function = lambda: self._call(lambda core, ch: core.error())
        self.frequency.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"FREQ"))
        self.period.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"PER"))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            if self._core.model is None:
                self._core.identify()
            return operation(self._core, self.channel.get())
