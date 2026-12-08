"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_daq970_ophyd import Keysight_daq970


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(name='keysight_daq970', virtual=False, tags=['Keysight DAQ970A / DAQ973A data acquisition', 'VISA', 'SCPI'],
                         ophyd_device=Keysight_daq970, ophyd_class_name='Keysight_daq970', **kwargs)
        self.config['channel'] = '101'


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None, config_dict=None, additional_info=None):
        super().__init__(parent, 'Keysight DAQ970A / DAQ973A data acquisition', data, settings_dict, config_dict, additional_info,
                         comboBoxes={})
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
