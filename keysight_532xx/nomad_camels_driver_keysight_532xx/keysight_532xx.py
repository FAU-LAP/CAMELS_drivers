"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_532xx_ophyd import Keysight_532xx


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_532xx', virtual=False, tags=['Keysight 53200 frequency counters', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_532xx, ophyd_class_name='Keysight_532xx', **kwargs)
        self.config["channel"] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight 53200 frequency counters', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
