#ifndef WEBSOCKET_CLIENT_H
#define WEBSOCKET_CLIENT_H

#include <WebSocketsClient.h>

// Callback тип для обработки входящих сообщений
typedef void (*MessageCallback)(String message);

class WebSocketClient {
public:
    WebSocketClient();
    
    void begin(const char* server, uint16_t port, const char* path, bool useSSL = false);
    void loop();
    bool sendMessage(String message);
    bool sendMessage(const char* message);
    bool isConnected();
    void setMessageCallback(MessageCallback callback);
    
    // Статический метод для обработки событий WebSocket
    static void webSocketEvent(WStype_t type, uint8_t* payload, size_t length);

private:
    WebSocketsClient _webSocket;
    static MessageCallback _messageCallback;
    static bool _connected;
};

#endif