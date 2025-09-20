"""
Player ship class
"""

import pygame
import math

class Player:
    def __init__(self, x, y, name="Player"):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.radius = 20
        self.health = 3
        self.max_health = 3
        self.name = name
        self.speed = 300
        self.shoot_cooldown = 0
        self.shoot_delay = 0.2  # seconds
        self.bullets = []
        
    def update(self, dt, screen_width, screen_height, sound_manager=None):
        """Update player state"""
        # Handle input
        keys = pygame.key.get_pressed()
        
        # Movement
        self.vx = 0
        self.vy = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.vy = self.speed
            
        # Normalize diagonal movement
        if self.vx != 0 and self.vy != 0:
            self.vx *= 0.707
            self.vy *= 0.707
            
        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Keep player on screen
        self.x = max(self.radius, min(screen_width - self.radius, self.x))
        self.y = max(self.radius, min(screen_height - self.radius, self.y))
        
        # Shooting
        self.shoot_cooldown -= dt
        if (keys[pygame.K_SPACE] and self.shoot_cooldown <= 0):
            self.shoot(sound_manager)
            self.shoot_cooldown = self.shoot_delay
            
    def shoot(self, sound_manager=None):
        """Create a bullet"""
        from .bullet import Bullet
        bullet = Bullet(self.x, self.y - 30, 0, -500, "player")
        self.bullets.append(bullet)
        if sound_manager:
            sound_manager.play_shoot()
        
    def take_damage(self, damage):
        """Take damage"""
        self.health -= damage
        self.health = max(0, self.health)
        
    def get_bullets(self):
        """Get bullets to add to game"""
        bullets = self.bullets.copy()
        self.bullets.clear()
        return bullets
        
    def render(self, screen):
        """Render the player ship"""
        # Draw ship body
        points = [
            (self.x, self.y - 20),
            (self.x - 15, self.y + 10),
            (self.x - 5, self.y + 5),
            (self.x + 5, self.y + 5),
            (self.x + 15, self.y + 10)
        ]
        pygame.draw.polygon(screen, (0, 255, 255), points)
        
        # Draw health bar
        bar_width = 40
        bar_height = 5
        bar_x = self.x - bar_width // 2
        bar_y = self.y - 35
        
        # Background
        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # Health
        health_width = int(bar_width * (self.health / self.max_health))
        pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, health_width, bar_height))
        
        # Draw player name
        font = pygame.font.Font(None, 24)
        name_text = font.render(self.name, True, (255, 255, 255))
        name_rect = name_text.get_rect(center=(self.x, self.y - 45))
        screen.blit(name_text, name_rect)
