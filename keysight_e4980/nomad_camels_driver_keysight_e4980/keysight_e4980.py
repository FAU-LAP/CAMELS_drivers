"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e4980_ophyd import Keysight_e4980


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e4980', virtual=False, tags=['Keysight E4980 precision LCR meter', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e4980, ophyd_class_name='Keysight_e4980', **kwargs)


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E4980 precision LCR meter', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
