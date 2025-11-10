#include "WebSocketClient.h"
#include "ArduinoJson.h"

// Инициализация статических членов
MessageCallback WebSocketClient::_messageCallback = nullptr;
bool WebSocketClient::_connected = false;

WebSocketClient::WebSocketClient() {
}

void WebSocketClient::begin(const char* server, uint16_t port, const char* path, bool useSSL) {
    if (useSSL) {
        _webSocket.beginSSL(server, port, path);
    } else {
        _webSocket.begin(server, port, path);
    }
    
    _webSocket.onEvent(WebSocketClient::webSocketEvent);
    _webSocket.setReconnectInterval(5000);
}

void WebSocketClient::loop() {
    _webSocket.loop();
}

bool WebSocketClient::sendMessage(String message) {
    if (_connected) {
        return _webSocket.sendTXT(message);
    }
    return false;
}

bool WebSocketClient::sendMessage(const char* message) {
    return sendMessage(String(message));
}

bool WebSocketClient::isConnected() {
    return _connected;
}

void WebSocketClient::setMessageCallback(MessageCallback callback) {
    _messageCallback = callback;
}

void WebSocketClient::webSocketEvent(WStype_t type, uint8_t* payload, size_t length) {
    switch (type) {
        case WStype_DISCONNECTED:
            Serial.println("[WSc] Disconnected from WebSocket server");
            _connected = false;
            break;
            
        case WStype_CONNECTED:
            Serial.println("[WSc] Connected to WebSocket server!");
            _connected = true;
            break;
            
        case WStype_TEXT: {
            String message = String((char*)payload);
            Serial.println("[WSc] Received: " + message);
            
            // Вызываем callback если установлен
            if (_messageCallback != nullptr) {
                _messageCallback(message);
            }
            break;
        }
            
        case WStype_BIN:
            Serial.printf("[WSc] Received binary data, length: %u\n", length);
            break;
            
        case WStype_ERROR:
            Serial.println("[WSc] WebSocket error occurred");
            break;
            
        case WStype_PING:
            Serial.println("[WSc] Ping received");
            break;
            
        case WStype_PONG:
            Serial.println("[WSc] Pong received");
            break;
            
        default:
            break;
    }
}