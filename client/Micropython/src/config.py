import ubinascii
import machine
import json
from src.constants import CONFIG_FILE,CLIENT_INFO_OBJECT_NAME,STA_CREDENT_OBJECT_NAME,AP_CREDENT_OBJECT_NAME

class ControllerConfig():
    def __init__(self):
        self.client_info={}
        self.sta_ssid=""
        self.sta_password=""
        self.ap_ssid=""
        self.ap_password=""
        self.config_file=CONFIG_FILE
        self.client_info_param_name = CLIENT_INFO_OBJECT_NAME
        self.sta_config_param_name=STA_CREDENT_OBJECT_NAME
        self.ap_config_param_name=AP_CREDENT_OBJECT_NAME
        self.mac = machine.unique_id()
        self.mac_hex = ubinascii.hexlify(self.mac).decode().upper()

    def _get_config_param(self,config_name)->dict:
        try:
            with open (self.config_file,'r') as f:
                data = json.load(f)
            return data[config_name]
        except Exception as e:
            print(f"Ошибка: {e}")
            return None



    def _set_sta_credentials(self,param):
        self.sta_ssid = param["sta_ssid"]
        self.sta_password = param["sta_password"]

    def _set_ap_credentials(self,param):
        self.ap_ssid = param["ap_ssid"]
        self.ap_password = param["ap_password"]

    def _set_ws_client_info(self,param):
        result = param.copy()
        result.update({"device_id":self.mac_hex[-8:]})
        self.client_info = result

    def setup(self):
        self._set_sta_credentials(self._get_config_param(self.sta_config_param_name))
        self._set_ap_credentials(self._get_config_param(self.ap_config_param_name))
        self._set_ws_client_info(self._get_config_param(self.client_info_param_name))


config = ControllerConfig()
config.setup()
# print(config.ap_password)