"""CAMELS adapter; instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_n6705(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", kind="config", metadata={"description": "Read and remove oldest SCPI error."})
    channel = Cpt(Custom_Function_Signal, name="channel", value='1', kind="config", metadata={"description": "Local channel selection; validated before measurement."})
    measure_voltage = Cpt(Custom_Function_SignalRO, name='measure_voltage', value=0.0, metadata={"units": 'V', "description": 'Measured voltage'})
    measure_current = Cpt(Custom_Function_SignalRO, name='measure_current', value=0.0, metadata={"units": 'A', "description": 'Measured current'})
    voltage_setpoint = Cpt(Custom_Function_SignalRO, name='voltage_setpoint', value=0.0, metadata={"units": 'V', "description": 'Read-only voltage setpoint'})
    current_setpoint = Cpt(Custom_Function_SignalRO, name='current_setpoint', value=0.0, metadata={"units": 'A', "description": 'Read-only current setpoint'})
    output_enabled = Cpt(Custom_Function_SignalRO, name='output_enabled', value=False, metadata={"units": '', "description": 'Read-only input/output state'})
    module_ID = Cpt(Custom_Function_SignalRO, name='module_ID', value='', metadata={"units": '', "description": 'Installed power module identifier'})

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
        self.measure_voltage.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"VOLT"))
        self.measure_current.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"CURR"))
        self.voltage_setpoint.read_function = lambda: self._call(lambda core, ch: core.level(ch,"VOLT"))
        self.current_setpoint.read_function = lambda: self._call(lambda core, ch: core.level(ch,"CURR"))
        self.output_enabled.read_function = lambda: self._call(lambda core, ch: core.output(ch))
        self.module_ID.read_function = lambda: self._call(lambda core, ch: core.module(ch))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            if self._core.model is None:
                self._core.identify()
            return operation(self._core, self.channel.get())
