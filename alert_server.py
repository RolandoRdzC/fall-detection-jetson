import socket
import json

HOST = '0.0.0.0'
PORT = 9999

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"TCP Alert Server running on port {PORT}...")

while True:
    client_socket, addr = server_socket.accept()
    
    try:
        data = client_socket.recv(1024).decode('utf-8')
        if data:
            alert = json.loads(data)
            print("\n" + "="*40)
            print(f"EMERGENCY ALERT FROM: {alert['camera_id']}")
            print(f"EVENT: {alert['event']}")
            print(f"TIME: {alert['timestamp']}")
            print("="*40 + "\n")
    except Exception as e:
        pass
    finally:
        client_socket.close()
