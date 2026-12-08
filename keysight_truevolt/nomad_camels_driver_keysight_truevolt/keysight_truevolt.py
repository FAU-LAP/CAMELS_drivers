"""NOMAD-CAMELS device registration and configuration GUI."""
from nomad_camels.main_classes import device_class
from .keysight_truevolt_ophyd import Keysight_Truevolt


class subclass(device_class.Device):
    def __init__(self, **kwargs):
        super().__init__(
            name="keysight_truevolt",
            virtual=False,
            tags=["DMM", "voltage", "current", "resistance", "frequency", "capacitance"],
            ophyd_device=Keysight_Truevolt,
            ophyd_class_name="Keysight_Truevolt",
            **kwargs,
        )
        self.config["nPLC"] = "1"


class subclass_config(device_class.Simple_Config):
    def __init__(self, parent=None, data="", settings_dict=None,
                 config_dict=None, additional_info=None):
        # Common integration times supported by all four models; additional
        # DIG-option settings are intentionally not offered in this version.
        comboboxes = {"nPLC": ["0.02", "0.2", "1", "10", "100"]}
        super().__init__(
            parent, "Keysight Truevolt (34460A/61A/65A/70A)", data,
            settings_dict, config_dict, additional_info, comboBoxes=comboboxes,
        )
        self.comboBox_connection_type.addItem("Local VISA")
        self.load_settings()
