"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_infiniivision_ophyd import Keysight_infiniivision


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_infiniivision', virtual=False, tags=['Keysight InfiniiVision X-Series oscilloscopes', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_infiniivision, ophyd_class_name='Keysight_infiniivision', **kwargs)
        self.config['channel'] = '1'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight InfiniiVision X-Series oscilloscopes', data, settings_dict, config_dict, additional_info,
                         comboBoxes={'channel': ['1', '2', '3', '4']})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
