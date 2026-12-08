"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_33xxx_ophyd import Keysight_33xxx


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_33xxx', virtual=False, tags=['Keysight Trueform waveform generator', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_33xxx, ophyd_class_name='Keysight_33xxx', **kwargs)
        self.config["channel"] = "1"


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight Trueform waveform generator', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
