#include <Arduino.h>
#include "WiFiManager.h"
#include "WebSocketClient.h"
#include "ArduinoJson.h"

// Настройки WiFi
const char* WIFI_SSID = "iPhone GaRaGe";
const char* WIFI_PASSWORD = "Sergo036@";

// Настройки WebSocket сервера
const char* WS_SERVER = "172.20.10.3";
const uint16_t WS_PORT = 8000;
const char* WS_PATH = "/ws";
const bool USE_SSL = false;

// Объекты
WiFiManager wifiManager(WIFI_SSID, WIFI_PASSWORD);
WebSocketClient webSocketClient;

// Таймеры
unsigned long lastMessageTime = 0;
const unsigned long MESSAGE_INTERVAL = 3000; // 3 секунды

// Счетчик сообщений
int messageCounter = 0;

bool connectionMessageSent = false; // Флаг для отслеживания отправки

String getNumericId() {
    String mac = WiFi.macAddress();
    mac.replace(":", "");
    uint32_t id = strtoul(mac.substring(6).c_str(), NULL, 16);
    return String(id);
}

String getDeviceInfo(){
    String jsonString;
    JsonDocument doc;
    doc["device_id"] = getNumericId();
    doc["username"] = "UserName";
    doc["usercar"] = "UserCar";
    doc["usernumber"] = "UserNumber";
    serializeJson(doc, jsonString);
    return jsonString;

}

void handleSendDeviceInfo(){
    if (connectionMessageSent) {
        return; // Уже отправили, не отправляем снова
    }
    String data = getDeviceInfo();
    if (webSocketClient.sendMessage(data)) {
        Serial.println("✓ Connection info sent: " + data);
        connectionMessageSent = true; // Помечаем как отправленное
    } else {
        Serial.println("✗ Failed to send connection info");
    }
     
}

// Callback для обработки входящих сообщений
void handleWebSocketMessage(String message) {
    Serial.println(">>> Callback handled: " + message);
    
    // Здесь можно парсить JSON или обрабатывать команды
    if (message.indexOf("command") != -1) {
        Serial.println(">>> Command detected in message");
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("=== ESP32 WebSocket Client ===");
    
    // Подключаемся к WiFi
    if (!wifiManager.connect()) {
        Serial.println("Failed to connect to WiFi. Restarting...");
        ESP.restart();
    }
    
    // Настраиваем и запускаем WebSocket клиент
    webSocketClient.begin(WS_SERVER, WS_PORT, WS_PATH, USE_SSL);
    webSocketClient.setMessageCallback(handleWebSocketMessage);
    
    Serial.println("WebSocket client initialized");
    Serial.println("Waiting for connection...");
}

void loop() {
    // Обновляем WebSocket клиент
    webSocketClient.loop();
    if (webSocketClient.isConnected()) handleSendDeviceInfo();
    
    // // Отправляем сообщение каждые 3 секунды если подключены
    // if (webSocketClient.isConnected() && 
    //     millis() - lastMessageTime > MESSAGE_INTERVAL) {
        
    //     messageCounter++;
        
    //     // Создаем JSON сообщение
    //     String message = "{\"device_id\":\"ESP32\",\"username\":" + String(messageCounter) + ",\"usercar\":" + String(millis()) + ",\"usernumber\":"+String(036)+"}";
        
    //     // Отправляем сообщение
    //     if (webSocketClient.sendMessage(message)) {
    //         Serial.println("Sent: " + message);
    //     } else {
    //         Serial.println("Failed to send message");
    //     }
        
    //     lastMessageTime = millis();
    // }
    
    // Проверяем соединение WiFi
    if (!wifiManager.isConnected()) {
        Serial.println("WiFi disconnected! Attempting reconnect...");
        if (wifiManager.connect()) {
            Serial.println("WiFi reconnected successfully");
        }
    }
    
    delay(100); // Небольшая задержка для стабильности
}