"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e3631x_ophyd import Keysight_e3631x


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e3631x', virtual=False, tags=['Keysight E36300 triple-output power supply', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e3631x, ophyd_class_name='Keysight_e3631x', **kwargs)
        self.config['channel'] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E36300 triple-output power supply', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2', '3']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
