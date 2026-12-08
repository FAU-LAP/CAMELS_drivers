"""CAMELS adapter; all instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_e3631x(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", metadata={"description": "Read and remove the oldest SCPI error."})
    channel = Cpt(Custom_Function_Signal, name='channel', value='1', kind="config", metadata={"description": "Local selection; validated before acquisition."})
    voltage_setpoint = Cpt(Custom_Function_Signal, name='voltage_setpoint', value=0.0, metadata={"units": 'V', "description": 'Voltage setpoint.'})
    current_limit = Cpt(Custom_Function_Signal, name='current_limit', value=0.0, metadata={"units": 'A', "description": 'Current limit.'})
    output = Cpt(Custom_Function_Signal, name='output', value=False, metadata={"units": '', "description": 'Writing False disables ALL outputs; True is rejected.'})
    measure_voltage = Cpt(Custom_Function_SignalRO, name='measure_voltage', value=0.0, metadata={"units": 'V', "description": 'Measure voltage.'})
    measure_current = Cpt(Custom_Function_SignalRO, name='measure_current', value=0.0, metadata={"units": 'A', "description": 'Measure current.'})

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
        self.voltage_setpoint.read_function = lambda: self._call(lambda core, ch: core.level(ch,"VOLT"))
        self.voltage_setpoint.put_function = lambda value: self._call(lambda core, ch: core.set_level(ch,"VOLT",value))
        self.current_limit.read_function = lambda: self._call(lambda core, ch: core.level(ch,"CURR"))
        self.current_limit.put_function = lambda value: self._call(lambda core, ch: core.set_level(ch,"CURR",value))
        self.output.read_function = lambda: self._call(lambda core, ch: core.output(ch))
        self.output.put_function = lambda value: self._call(lambda core, ch: core.set_output(ch,value))
        self.measure_voltage.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"VOLT"))
        self.measure_current.read_function = lambda: self._call(lambda core, ch: core.measure(ch,"CURR"))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            ch = self.channel.get()
            return operation(self._core, ch)
