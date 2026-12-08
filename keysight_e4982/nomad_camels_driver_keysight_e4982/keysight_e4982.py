"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e4982_ophyd import Keysight_e4982


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e4982', virtual=False, tags=['Keysight E4982 RF LCR meter', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e4982, ophyd_class_name='Keysight_e4982', **kwargs)


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E4982 RF LCR meter', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
