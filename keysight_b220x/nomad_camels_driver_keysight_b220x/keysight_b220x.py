"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_b220x_ophyd import Keysight_b220x


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_b220x', virtual=False, tags=['Keysight B2200A / B2201A low-leakage switch matrices', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_b220x, ophyd_class_name='Keysight_b220x', **kwargs)
        self.config['crosspoint'] = '10101'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight B2200A / B2201A low-leakage switch matrices', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
