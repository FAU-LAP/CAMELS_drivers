"""CAMELS adapter; all instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_e4981(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", metadata={"description": "Read and remove the oldest SCPI error."})
    frequency = Cpt(Custom_Function_Signal, name='frequency', value=1000.0, metadata={"units": 'Hz', "description": 'Frequency.'})
    capacitance_parallel = Cpt(Custom_Function_SignalRO, name='capacitance_parallel', value=0.0, metadata={"units": 'F', "description": 'Capacitance parallel.'})
    dissipation_factor = Cpt(Custom_Function_SignalRO, name='dissipation_factor', value=0.0, metadata={"units": '', "description": 'Dissipation factor.'})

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
        self.error.read_function = lambda: self._call(lambda core, ch: (core.channel(), core.error())[1])
        self.frequency.read_function = lambda: self._call(lambda core, ch: core.frequency())
        self.frequency.put_function = lambda value: self._call(lambda core, ch: core.set_frequency(value))
        self.capacitance_parallel.read_function = lambda: self._call(lambda core, ch: core.measure(0))
        self.dissipation_factor.read_function = lambda: self._call(lambda core, ch: core.measure(1))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            ch = 1
            return operation(self._core, ch)
