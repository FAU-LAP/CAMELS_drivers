"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_el30000_ophyd import Keysight_el30000


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_el30000', virtual=False, tags=['Keysight EL30000 electronic loads', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_el30000, ophyd_class_name='Keysight_el30000', **kwargs)
        self.config["channel"] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight EL30000 electronic loads', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
