"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_34420a_ophyd import Keysight_34420a


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_34420a', virtual=False, tags=['Keysight 34420A nanovoltmeter', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_34420a, ophyd_class_name='Keysight_34420a', **kwargs)


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight 34420A nanovoltmeter', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
