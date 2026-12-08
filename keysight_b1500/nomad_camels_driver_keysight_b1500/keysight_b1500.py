"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_b1500_ophyd import Keysight_b1500


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_b1500', virtual=False, tags=['Keysight B1500A semiconductor device analyzer', 'VISA', 'Diagnostics'],
                         ophyd_device=Keysight_b1500, ophyd_class_name='Keysight_b1500', **kwargs)


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight B1500A semiconductor device analyzer', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
