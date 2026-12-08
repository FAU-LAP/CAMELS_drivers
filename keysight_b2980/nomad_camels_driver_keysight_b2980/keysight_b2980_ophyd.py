"""CAMELS adapter; all instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_b2980(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", metadata={"description": "Read and remove the oldest SCPI error."})
    input_enabled = Cpt(Custom_Function_Signal, name='input_enabled', value=False, metadata={"units": '', "description": 'Input enabled.'})
    measure_current = Cpt(Custom_Function_SignalRO, name='measure_current', value=0.0, metadata={"units": 'A', "description": 'Measure current.'})
    measure_charge = Cpt(Custom_Function_SignalRO, name='measure_charge', value=0.0, metadata={"units": 'C', "description": 'Measure charge.'})
    measure_voltage = Cpt(Custom_Function_SignalRO, name='measure_voltage', value=0.0, metadata={"units": 'V', "description": 'Measure voltage.'})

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
        self.input_enabled.read_function = lambda: self._call(lambda core, ch: core.input_state())
        self.input_enabled.put_function = lambda value: self._call(lambda core, ch: core.set_input(value))
        self.measure_current.read_function = lambda: self._call(lambda core, ch: core.measure("CURR"))
        self.measure_charge.read_function = lambda: self._call(lambda core, ch: core.measure("CHAR"))
        self.measure_voltage.read_function = lambda: self._call(lambda core, ch: core.measure("VOLT"))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            ch = 1
            return operation(self._core, ch)
