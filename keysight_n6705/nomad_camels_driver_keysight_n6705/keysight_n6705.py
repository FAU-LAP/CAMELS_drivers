"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_n6705_ophyd import Keysight_n6705


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_n6705', virtual=False, tags=['Keysight N6705 DC power analyzers', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_n6705, ophyd_class_name='Keysight_n6705', **kwargs)
        self.config["channel"] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight N6705 DC power analyzers', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2', '3', '4']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
