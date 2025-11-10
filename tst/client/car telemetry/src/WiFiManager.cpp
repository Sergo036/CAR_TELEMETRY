#include "WiFiManager.h"

WiFiManager::WiFiManager(const char* ssid, const char* password) 
    : _ssid(ssid), _password(password) {
}

bool WiFiManager::connect(int timeout) {
    Serial.println("Connecting to WiFi...");
    Serial.println("SSID: " + String(_ssid));
    
    WiFi.begin(_ssid, _password);
    
    unsigned long startTime = millis();
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
        
        if (millis() - startTime > timeout) {
            Serial.println("\nWiFi connection timeout!");
            return false;
        }
    }
    
    Serial.println("\nWiFi connected successfully!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    
    return true;
}

bool WiFiManager::isConnected() {
    return WiFi.status() == WL_CONNECTED;
}

void WiFiManager::disconnect() {
    WiFi.disconnect();
    Serial.println("WiFi disconnected");
}

IPAddress WiFiManager::getLocalIP() {
    return WiFi.localIP();
}