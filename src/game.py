"""
Main game class that manages game state and modes
"""

import pygame
import random
import math
from .player import Player
from .enemy import Enemy
from .bullet import Bullet
from .network_v2 import NetworkManagerV2 as NetworkManager
from .sound import SoundManager

class Game:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.players = []
        self.enemies = []
        self.bullets = []
        self.particles = []
        self.score = 0
        self.game_over = False
        self.mode = None
        self.network_manager = None
        self.sound_manager = SoundManager()
        
        # Game settings
        self.enemy_spawn_timer = 0
        self.enemy_spawn_delay = 0.5  # seconds - spawn more frequently
        self.max_enemies = 15
        
    def start_single_player(self):
        """Start single player mode"""
        self.mode = "single_player"
        self.reset_game()
        
        # Create player
        player = Player(self.width // 2, self.height - 100, "Player")
        self.players = [player]
        
    def start_multiplayer(self, host=True, server_ip="localhost", player_name="Player"):
        """Start multiplayer mode"""
        self.mode = "multiplayer"
        self.reset_game()
        
        # Initialize network manager
        self.network_manager = NetworkManager()
        
        if host:
            # Start hosting
            if self.network_manager.start_server():
                print("Server started on port 22690")
            else:
                print("Failed to start server")
                return
        else:
            # Connect to server
            if self.network_manager.connect_to_server(server_ip):
                print(f"Connected to server at {server_ip}:22690")
            else:
                print(f"Failed to connect to {server_ip}:22690")
                return
        
        # Create local player with custom name
        player = Player(self.width // 2, self.height - 100, player_name)
        self.players = [player]
        
        
    def reset_game(self):
        """Reset game state"""
        self.players = []
        self.enemies = []
        self.bullets = []
        self.particles = []
        self.score = 0
        self.game_over = False
        self.enemy_spawn_timer = 0
        
    def update(self, dt, mode):
        """Update game logic"""
        if self.game_over:
            return
            
        # Update players
        for player in self.players:
            player.update(dt, self.width, self.height, self.sound_manager)
            # Add player bullets to game
            for bullet in player.get_bullets():
                self.bullets.append(bullet)
            
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(dt, self.width, self.height)
            # Add enemy bullets to game
            for bullet in enemy.get_bullets():
                self.bullets.append(bullet)
            if enemy.y > self.height:
                self.enemies.remove(enemy)
                
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update(dt)
            if (bullet.x < 0 or bullet.x > self.width or 
                bullet.y < 0 or bullet.y > self.height):
                self.bullets.remove(bullet)
                
        # Update particles
        for particle in self.particles[:]:
            particle.update(dt)
            if particle.life <= 0:
                self.particles.remove(particle)
        
        # Spawn enemies (single player only)
        if mode == "single_player":
            self.enemy_spawn_timer += dt
            if (self.enemy_spawn_timer >= self.enemy_spawn_delay and 
                len(self.enemies) < self.max_enemies):
                self.spawn_enemy()
                self.enemy_spawn_timer = 0
                
        # Check collisions
        self.check_collisions()
        
        # Handle network communication (multiplayer)
        if mode == "multiplayer" and self.network_manager:
            self.network_manager.update(self)
            
    def spawn_enemy(self):
        """Spawn a new enemy"""
        x = random.randint(50, self.width - 50)
        y = random.randint(-50, -20)  # Closer to screen
        enemy = Enemy(x, y)
        # Make enemies move faster and more predictably
        enemy.vy = random.uniform(80, 150)  # Faster downward movement
        enemy.vx = random.uniform(-30, 30)  # Some horizontal movement
        self.enemies.append(enemy)
        
    def check_collisions(self):
        """Check for collisions between game objects"""
        # Player bullets vs enemies
        for bullet in self.bullets[:]:
            if bullet.owner == "player":
                for enemy in self.enemies[:]:
                    if self.check_collision(bullet, enemy):
                        self.bullets.remove(bullet)
                        self.enemies.remove(enemy)
                        self.score += 10
                        self.create_explosion(enemy.x, enemy.y)
                        self.sound_manager.play_explosion()
                        break
                        
        # Enemy bullets vs players
        for bullet in self.bullets[:]:
            if bullet.owner == "enemy":
                for player in self.players:
                    if self.check_collision(bullet, player):
                        self.bullets.remove(bullet)
                        player.take_damage(1)
                        self.sound_manager.play_hit()
                        if player.health <= 0:
                            self.game_over = True
                        break
                        
        # Enemies vs players
        for enemy in self.enemies[:]:
            for player in self.players:
                if self.check_collision(enemy, player):
                    self.enemies.remove(enemy)
                    player.take_damage(1)
                    self.sound_manager.play_hit()
                    if player.health <= 0:
                        self.game_over = True
                    break
                    
    def check_collision(self, obj1, obj2):
        """Check collision between two objects"""
        distance = math.sqrt((obj1.x - obj2.x)**2 + (obj1.y - obj2.y)**2)
        return distance < (obj1.radius + obj2.radius)
        
    def create_explosion(self, x, y):
        """Create explosion particles"""
        for _ in range(10):
            particle = Particle(x, y)
            self.particles.append(particle)
            
    def add_bullet(self, bullet):
        """Add a bullet to the game"""
        self.bullets.append(bullet)
        
    def is_game_over(self):
        """Check if game is over"""
        return self.game_over
        
    def render(self, screen):
        """Render the game"""
        # Draw stars background
        self.draw_stars(screen)
        
        # Draw game objects
        for player in self.players:
            player.render(screen)
            
        # Draw remote players from network
        if self.network_manager and self.network_manager.players:
            for player_id, player_data in self.network_manager.players.items():
                # Don't draw the local player twice - exclude local player ID
                if player_id != "local_player":
                    self.render_remote_player(screen, player_data)
            
        for enemy in self.enemies:
            enemy.render(screen)
            
        for bullet in self.bullets:
            bullet.render(screen)
            
        for particle in self.particles:
            particle.render(screen)
            
        # Draw UI
        self.draw_ui(screen)
        
    def draw_stars(self, screen):
        """Draw starfield background"""
        for i in range(100):
            x = (i * 37) % self.width
            y = (i * 23) % self.height
            brightness = (i * 7) % 255
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (x, y), 1)
            
    def draw_ui(self, screen):
        """Draw user interface"""
        font = pygame.font.Font(None, 36)
        
        # Score
        score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))
        
        # Health
        if self.players:
            health_text = font.render(f"Health: {self.players[0].health}", True, (255, 255, 255))
            screen.blit(health_text, (10, 50))
            
        # Enemy count (debug)
        enemy_text = font.render(f"Enemies: {len(self.enemies)}", True, (255, 255, 255))
        screen.blit(enemy_text, (10, 90))
        
        # Network players count (debug)
        if self.network_manager:
            network_text = font.render(f"Network Players: {len(self.network_manager.players)}", True, (255, 255, 255))
            screen.blit(network_text, (10, 130))
            
        # Game over
        if self.game_over:
            game_over_text = font.render("GAME OVER - Press ESC to return to menu", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(self.width//2, self.height//2))
            screen.blit(game_over_text, text_rect)
            
    def render_remote_player(self, screen, player_data):
        """Render a remote player"""
        x = player_data.get('x', 0)
        y = player_data.get('y', 0)
        health = player_data.get('health', 3)
        name = player_data.get('name', 'Remote Player')
        
        # Draw remote player ship (different color)
        points = [
            (x, y - 20),
            (x - 15, y + 10),
            (x - 5, y + 5),
            (x + 5, y + 5),
            (x + 15, y + 10)
        ]
        pygame.draw.polygon(screen, (255, 100, 255), points)  # Purple for remote players
        
        # Draw health bar
        bar_width = 40
        bar_height = 5
        bar_x = x - bar_width // 2
        bar_y = y - 35
        
        # Background
        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # Health
        health_width = int(bar_width * (health / 3))
        pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, health_width, bar_height))
        
        # Draw player name
        font = pygame.font.Font(None, 24)
        name_text = font.render(name, True, (255, 255, 255))
        name_rect = name_text.get_rect(center=(x, y - 45))
        screen.blit(name_text, name_rect)


class Particle:
    """Simple particle for explosions"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-100, 100)
        self.vy = random.uniform(-100, 100)
        self.life = 1.0
        self.max_life = 1.0
        self.color = (255, random.randint(100, 255), 0)
        
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        self.vx *= 0.98
        self.vy *= 0.98
        
    def render(self, screen):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            size = int(5 * (self.life / self.max_life))
            color = (*self.color[:3], alpha)
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)
            
    def render_remote_player(self, screen, player_data):
        """Render a remote player"""
        x = player_data.get('x', 0)
        y = player_data.get('y', 0)
        health = player_data.get('health', 3)
        name = player_data.get('name', 'Remote Player')
        
        # Draw remote player ship (different color)
        points = [
            (x, y - 20),
            (x - 15, y + 10),
            (x - 5, y + 5),
            (x + 5, y + 5),
            (x + 15, y + 10)
        ]
        pygame.draw.polygon(screen, (255, 100, 255), points)  # Purple for remote players
        
        # Draw health bar
        bar_width = 40
        bar_height = 5
        bar_x = x - bar_width // 2
        bar_y = y - 35
        
        # Background
        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # Health
        health_width = int(bar_width * (health / 3))
        pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, health_width, bar_height))
        
        # Draw player name
        font = pygame.font.Font(None, 24)
        name_text = font.render(name, True, (255, 255, 255))
        name_rect = name_text.get_rect(center=(x, y - 45))
        screen.blit(name_text, name_rect)
