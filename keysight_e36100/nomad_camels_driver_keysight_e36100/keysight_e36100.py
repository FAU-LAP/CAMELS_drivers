"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e36100_ophyd import Keysight_e36100


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e36100', virtual=False, tags=['Keysight E36100 bench power supplies', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e36100, ophyd_class_name='Keysight_e36100', **kwargs)


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E36100 bench power supplies', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
