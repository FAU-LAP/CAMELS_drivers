"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e36200_ophyd import Keysight_e36200


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e36200', virtual=False, tags=['Keysight E36200 autoranging power supplies', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e36200, ophyd_class_name='Keysight_e36200', **kwargs)
        self.config["channel"] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E36200 autoranging power supplies', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
