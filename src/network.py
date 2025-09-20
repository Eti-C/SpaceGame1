"""
Network multiplayer system
"""

import socket
import threading
import json
import time

class NetworkManager:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.is_host = False
        self.players = {}
        self.server_thread = None
        self.running = False
        self.client_sockets = []  # Track connected clients
        self.local_player_id = "local_player"
        
    def start_server(self, port=22690):
        """Start hosting a game"""
        self.is_host = True
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.socket.bind(('', port))
            self.socket.listen(4)  # Max 4 players
            self.connected = True
            self.running = True
            self._connection_time = time.time()
            
            # Start server thread
            self.server_thread = threading.Thread(target=self._server_loop)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            # Start server update thread
            self.update_thread = threading.Thread(target=self._server_update_loop)
            self.update_thread.daemon = True
            self.update_thread.start()
            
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
            self._connection_time = time.time()
            
            # Start client thread
            self.server_thread = threading.Thread(target=self._client_loop)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            return True
        except Exception as e:
            print(f"Failed to connect to server: {e}")
            return False
            
    def _server_loop(self):
        """Server main loop"""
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
                
    def _server_update_loop(self):
        """Server update loop for sending data to clients"""
        while self.running and self.is_host:
            try:
                # Send server's own player data to all clients
                if hasattr(self, '_server_player_data'):
                    self._broadcast({
                        'type': 'player_update',
                        'player_id': 'host_player',
                        'data': self._server_player_data
                    })
                time.sleep(0.016)  # ~60 FPS
            except Exception as e:
                print(f"Server update error: {e}")
                break
                
    def _client_loop(self):
        """Client main loop"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(1024)
                if not data:
                    break
                    
                # Handle multiple JSON messages in one packet
                messages = data.decode().split('\n')
                for msg in messages:
                    if msg.strip():
                        try:
                            message = json.loads(msg.strip())
                            self._handle_message(message)
                        except json.JSONDecodeError as e:
                            print(f"Client JSON decode error: {e}, data: {msg}")
                            continue
                
            except Exception as e:
                if self.running:
                    print(f"Client error: {e}")
                break
                
    def _handle_client(self, client_socket, address):
        """Handle individual client connection"""
        self.client_sockets.append(client_socket)
        print(f"Client connected: {address}")
        
        while self.running:
            try:
                data = client_socket.recv(1024)
                if not data:
                    break
                    
                # Handle multiple JSON messages in one packet
                messages = data.decode().split('\n')
                for msg in messages:
                    if msg.strip():
                        try:
                            message = json.loads(msg.strip())
                            self._handle_message(message)
                            
                            # Broadcast to other clients
                            self._broadcast(message, exclude=client_socket)
                        except json.JSONDecodeError as e:
                            print(f"JSON decode error: {e}, data: {msg}")
                            continue
                
            except Exception as e:
                print(f"Client handler error: {e}")
                break
                
        # Remove client from list
        if client_socket in self.client_sockets:
            self.client_sockets.remove(client_socket)
        client_socket.close()
        print(f"Client disconnected: {address}")
        
    def _handle_message(self, message):
        """Handle incoming network message"""
        msg_type = message.get('type')
        
        if msg_type == 'player_update':
            player_id = message.get('player_id')
            player_data = message.get('data')
            self.players[player_id] = player_data
            
        elif msg_type == 'bullet_fired':
            # Handle bullet creation
            pass
            
        elif msg_type == 'player_died':
            # Handle player death
            pass
            
    def _broadcast(self, message, exclude=None):
        """Broadcast message to all connected clients"""
        for client_socket in self.client_sockets[:]:  # Use slice to avoid modification during iteration
            if client_socket != exclude:
                try:
                    client_socket.send((json.dumps(message) + '\n').encode())
                except Exception as e:
                    print(f"Failed to send to client: {e}")
                    # Remove failed client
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
            self.socket.send((json.dumps(message) + '\n').encode())
        except Exception as e:
            print(f"Failed to send update: {e}")
            # Mark as disconnected if send fails
            self.connected = False
            
    def send_bullet_fired(self, bullet_data):
        """Send bullet fired event"""
        if not self.connected:
            return
            
        message = {
            'type': 'bullet_fired',
            'data': bullet_data
        }
        
        try:
            self.socket.send((json.dumps(message) + '\n').encode())
        except Exception as e:
            print(f"Failed to send bullet: {e}")
            
    def update(self, game):
        """Update network state"""
        if not self.connected:
            return
            
        # Send local player updates (with a small delay to allow connection to stabilize)
        if game.players and hasattr(self, '_connection_time'):
            if time.time() - self._connection_time > 1.0:  # Wait 1 second after connection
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
                    # Store server player data for broadcasting
                    self._server_player_data = player_data
                else:
                    # Send client player data
                    self.send_player_update(player_data)
            
    def disconnect(self):
        """Disconnect from network"""
        self.running = False
        self.connected = False
        
        if self.socket:
            self.socket.close()
            
        if self.server_thread:
            self.server_thread.join(timeout=1)
