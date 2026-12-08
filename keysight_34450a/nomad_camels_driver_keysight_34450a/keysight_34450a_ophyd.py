"""CAMELS adapter; instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_34450a(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", kind="config", metadata={"description": "Read and remove instrument error."})
    voltage_dc = Cpt(Custom_Function_SignalRO, name='voltage_dc', value=0.0, metadata={"units": 'V', "description": 'Voltage dc using instrument defaults'})
    voltage_ac = Cpt(Custom_Function_SignalRO, name='voltage_ac', value=0.0, metadata={"units": 'V', "description": 'Voltage ac using instrument defaults'})
    current_dc = Cpt(Custom_Function_SignalRO, name='current_dc', value=0.0, metadata={"units": 'A', "description": 'Current dc using instrument defaults'})
    current_ac = Cpt(Custom_Function_SignalRO, name='current_ac', value=0.0, metadata={"units": 'A', "description": 'Current ac using instrument defaults'})
    resistance = Cpt(Custom_Function_SignalRO, name='resistance', value=0.0, metadata={"units": 'ohm', "description": 'Resistance using instrument defaults'})
    resistance_4wire = Cpt(Custom_Function_SignalRO, name='resistance_4wire', value=0.0, metadata={"units": 'ohm', "description": 'Resistance 4wire using instrument defaults'})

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
        self.voltage_dc.read_function = lambda: self._call(lambda core, ch: core.measure('VOLT:DC'))
        self.voltage_ac.read_function = lambda: self._call(lambda core, ch: core.measure('VOLT:AC'))
        self.current_dc.read_function = lambda: self._call(lambda core, ch: core.measure('CURR:DC'))
        self.current_ac.read_function = lambda: self._call(lambda core, ch: core.measure('CURR:AC'))
        self.resistance.read_function = lambda: self._call(lambda core, ch: core.measure('RES'))
        self.resistance_4wire.read_function = lambda: self._call(lambda core, ch: core.measure('FRES'))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            if self._core.model is None:
                self._core.identify()
            return operation(self._core, 1)
