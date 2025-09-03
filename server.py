import socket
import threading

# Server configuration
HOST = '0.0.0.0'  # Listen on all available network interfaces
PORT = 6889

# Data structures to hold connected clients and usernames
clients = {}
usernames = {}

def broadcast(message, sender=None):
    """Broadcasts a message to all connected clients except the sender."""
    for client in clients:
        if client != sender:
            try:
                client.sendall(message.encode('utf-8'))
            except:
                remove_client(client)

def private_message(sender_client, target_username, message):
    """Send a private message to a specific user if online."""
    target_client = usernames.get(target_username)
    if target_client:
        try:
            sender_username = clients[sender_client]
            target_client.sendall(f"PM:{sender_username}:{message}".encode('utf-8'))
        except:
            remove_client(target_client)
    else:
        sender_client.sendall("ERROR:User not found or offline.".encode('utf-8'))

def handle_client(client_socket):
    """Handle client connection, message receipt, and broadcasting."""
    try:
        # Initial username setup
        username = client_socket.recv(1024).decode('utf-8').split(":", 1)[1]
        if username in usernames.values():
            client_socket.sendall("USERNAME_EXISTS:".encode('utf-8'))
            client_socket.close()
            return
        else:
            clients[client_socket] = username
            usernames[username] = client_socket
            print(f"{username} has connected.")
            broadcast(f"USER_LIST:{':'.join(usernames.keys())}")

        while True:
            data = client_socket.recv(1024).decode('utf-8')
            if data.startswith("ALL:"):
                # Broadcast to all users
                message = data.split(":", 1)[1]
                broadcast(f"MESSAGE:{username}:{message}", sender=client_socket)
            elif data.startswith("PM:"):
                # Private message
                _, target_username, message = data.split(":", 2)
                private_message(client_socket, target_username, message)
            else:
                print(f"Unknown command: {data}")

    except Exception as e:
        print(f"Error handling client {clients.get(client_socket, 'Unknown')}: {e}")
    finally:
        remove_client(client_socket)

def remove_client(client_socket):
    """Removes client from connected clients list and notifies others."""
    username = clients.pop(client_socket, None)
    if username:
        usernames.pop(username, None)
        client_socket.close()
        print(f"{username} has disconnected.")
        broadcast(f"USER_LIST:{':'.join(usernames.keys())}")

def start_server():
    """Start the chat server and listen for new clients."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    print(f"Server started on {HOST}:{PORT}")

    while True:
        client_socket, client_address = server_socket.accept()
        print(f"New connection from {client_address}")
        threading.Thread(target=handle_client, args=(client_socket,), daemon=True).start()

if __name__ == "__main__":
    start_server()
