"""
Simplified network multiplayer system
"""

import socket
import threading
import json
import time

class NetworkManagerV2:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.is_host = False
        self.players = {}
        self.running = False
        self.client_sockets = []
        self.local_player_id = "local_player"
        self.connection_time = 0
        self.player_counter = 0
        
    def start_server(self, port=22690):
        """Start hosting a game"""
        self.is_host = True
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.socket.bind(('', port))
            self.socket.listen(4)
            self.connected = True
            self.running = True
            self.connection_time = time.time()
            
            print(f"Server started on port {port}")
            
            # Start server thread
            self.server_thread = threading.Thread(target=self._server_loop)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            return True
        except Exception as e:
            print(f"Failed to start server: {e}")
            return False
            
    def connect_to_server(self, host, port=22690):
        """Connect to a hosted game"""
        self.is_host = False
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            self.socket.connect((host, port))
            self.connected = True
            self.running = True
            self.connection_time = time.time()
            
            print(f"Connected to server at {host}:{port}")
            
            # Start client thread
            self.client_thread = threading.Thread(target=self._client_loop)
            self.client_thread.daemon = True
            self.client_thread.start()
            
            return True
        except Exception as e:
            print(f"Failed to connect to server: {e}")
            return False
            
    def _server_loop(self):
        """Server main loop - accept connections"""
        while self.running:
            try:
                client_socket, address = self.socket.accept()
                print(f"Client connected: {address}")
                
                # Handle client in separate thread
                client_thread = threading.Thread(
                    target=self._handle_client, 
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
                
            except Exception as e:
                if self.running:
                    print(f"Server error: {e}")
                break
                
    def _client_loop(self):
        """Client main loop - receive data"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(1024)
                if not data:
                    break
                    
                message = json.loads(data.decode())
                self._handle_message(message)
                
            except Exception as e:
                if self.running:
                    print(f"Client error: {e}")
                break
                
    def _handle_client(self, client_socket, address):
        """Handle individual client connection"""
        self.client_sockets.append(client_socket)
        self.player_counter += 1
        client_player_id = f"client_{self.player_counter}"
        print(f"Client handler started for {address} as {client_player_id}")
        
        while self.running:
            try:
                data = client_socket.recv(1024)
                if not data:
                    break
                    
                message = json.loads(data.decode())
                # Update the player ID to be unique for this client
                if message.get('type') == 'player_update':
                    message['player_id'] = client_player_id
                
                self._handle_message(message)
                
                # Broadcast to other clients
                self._broadcast(message, exclude=client_socket)
                
            except Exception as e:
                print(f"Client handler error: {e}")
                break
                
        # Cleanup
        if client_socket in self.client_sockets:
            self.client_sockets.remove(client_socket)
        # Remove this client's player data
        if client_player_id in self.players:
            del self.players[client_player_id]
        client_socket.close()
        print(f"Client disconnected: {address}")
        
    def _handle_message(self, message):
        """Handle incoming network message"""
        msg_type = message.get('type')
        
        if msg_type == 'player_update':
            player_id = message.get('player_id')
            player_data = message.get('data')
            self.players[player_id] = player_data
            print(f"Updated player {player_id}: {player_data.get('name', 'Unknown')}")
            
    def _broadcast(self, message, exclude=None):
        """Broadcast message to all connected clients"""
        for client_socket in self.client_sockets[:]:
            if client_socket != exclude:
                try:
                    client_socket.send(json.dumps(message).encode())
                except Exception as e:
                    print(f"Failed to send to client: {e}")
                    if client_socket in self.client_sockets:
                        self.client_sockets.remove(client_socket)
                        
    def send_player_update(self, player_data):
        """Send player state update"""
        if not self.connected or not self.socket:
            return
            
        message = {
            'type': 'player_update',
            'player_id': self.local_player_id,
            'data': player_data
        }
        
        try:
            self.socket.send(json.dumps(message).encode())
        except Exception as e:
            print(f"Failed to send update: {e}")
            self.connected = False
            
    def update(self, game):
        """Update network state"""
        if not self.connected:
            return
            
        # Wait a bit for connection to stabilize
        if time.time() - self.connection_time < 2.0:
            return
            
        if game.players:
            player = game.players[0]
            player_data = {
                'x': player.x,
                'y': player.y,
                'health': player.health,
                'name': player.name,
                'bullets': [{'x': b.x, 'y': b.y, 'vx': b.vx, 'vy': b.vy} 
                           for b in player.get_bullets()]
            }
            
            if self.is_host:
                # Store host player data for broadcasting
                self.players['host_player'] = player_data
                # Broadcast to all clients
                self._broadcast({
                    'type': 'player_update',
                    'player_id': 'host_player',
                    'data': player_data
                })
            else:
                # Send client player data
                self.send_player_update(player_data)
                
    def disconnect(self):
        """Disconnect from network"""
        self.running = False
        self.connected = False
        
        if self.socket:
            self.socket.close()
            
        if hasattr(self, 'server_thread'):
            self.server_thread.join(timeout=1)
        if hasattr(self, 'client_thread'):
            self.client_thread.join(timeout=1)
