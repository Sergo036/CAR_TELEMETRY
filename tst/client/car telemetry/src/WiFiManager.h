#ifndef WIFI_MANAGER_H
#define WIFI_MANAGER_H

#include <WiFi.h>

class WiFiManager {
public:
    WiFiManager(const char* ssid, const char* password);
    bool connect(int timeout = 15000);
    bool isConnected();
    void disconnect();
    IPAddress getLocalIP();

private:
    const char* _ssid;
    const char* _password;
};

#endif