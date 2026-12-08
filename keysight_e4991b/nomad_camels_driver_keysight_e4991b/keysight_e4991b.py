"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_e4991b_ophyd import Keysight_e4991b


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_e4991b', virtual=False, tags=['Keysight E4991B impedance analyzer', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_e4991b, ophyd_class_name='Keysight_e4991b', **kwargs)
        self.config['sweep_point'] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight E4991B impedance analyzer', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
