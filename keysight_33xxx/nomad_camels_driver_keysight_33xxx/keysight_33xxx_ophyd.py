"""CAMELS adapter; all instrument I/O occurs on explicit signal access."""
from threading import RLock
from ophyd import Component as Cpt
from nomad_camels.bluesky_handling.visa_signal import VISA_Device
from nomad_camels.bluesky_handling.custom_function_signal import Custom_Function_Signal, Custom_Function_SignalRO
from .core import Driver


class Keysight_33xxx(VISA_Device):
    device_ID = Cpt(Custom_Function_SignalRO, name="device_ID", value="", kind="config")
    error = Cpt(Custom_Function_SignalRO, name="error", value="", metadata={"description": "Read and remove the oldest SCPI error."})
    channel = Cpt(Custom_Function_Signal, name="channel", value="1", kind="config", metadata={"description": "Physical channel, validated against detected model."})
    waveform = Cpt(Custom_Function_Signal, name='waveform', value='SIN', metadata={"units": '', "description": 'Waveform.'})
    frequency = Cpt(Custom_Function_Signal, name='frequency', value=1000.0, metadata={"units": 'Hz', "description": 'Frequency.'})
    amplitude = Cpt(Custom_Function_Signal, name='amplitude', value=0.1, metadata={"units": 'V', "description": 'Amplitude in volts peak-to-peak.'})
    offset = Cpt(Custom_Function_Signal, name='offset', value=0.0, metadata={"units": 'V', "description": 'Offset.'})
    load = Cpt(Custom_Function_Signal, name='load', value='50', metadata={"units": '', "description": 'Load.'})
    output = Cpt(Custom_Function_Signal, name='output', value=False, metadata={"units": '', "description": 'Output.'})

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
        self.waveform.read_function = lambda: self._call(lambda core, ch: core.get(ch, "waveform"))
        self.waveform.put_function = lambda value: self._call(lambda core, ch: core.set(ch, "waveform", value))
        self.frequency.read_function = lambda: self._call(lambda core, ch: core.get(ch, "frequency"))
        self.frequency.put_function = lambda value: self._call(lambda core, ch: core.set(ch, "frequency", value))
        self.amplitude.read_function = lambda: self._call(lambda core, ch: core.get(ch, "amplitude"))
        self.amplitude.put_function = lambda value: self._call(lambda core, ch: core.set(ch, "amplitude", value))
        self.offset.read_function = lambda: self._call(lambda core, ch: core.get(ch, "offset"))
        self.offset.put_function = lambda value: self._call(lambda core, ch: core.set(ch, "offset", value))
        self.load.read_function = lambda: self._call(lambda core, ch: core.load(ch))
        self.load.put_function = lambda value: self._call(lambda core, ch: core.set_load(ch, value))
        self.output.read_function = lambda: self._call(lambda core, ch: core.output(ch))
        self.output.put_function = lambda value: self._call(lambda core, ch: core.set_output(ch, value))

    def _call(self, operation):
        with self._lock:
            resource = self.visa_instrument
            if self._core is None or self._core.resource is not resource:
                self._core = Driver(resource)
            ch = self.channel.get()
            return operation(self._core, ch)
