"""
Enemy ship class
"""

import pygame
import random
import math

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-50, 50)
        self.vy = random.uniform(50, 100)
        self.radius = 15
        self.health = 1
        self.speed = random.uniform(50, 150)
        self.shoot_cooldown = 0
        self.shoot_delay = random.uniform(1.0, 3.0)
        self.bullets = []
        self.type = random.choice(["basic", "fast", "heavy"])
        
        # Adjust stats based on type
        if self.type == "fast":
            self.speed *= 1.5
            self.radius = 12
        elif self.type == "heavy":
            self.health = 2
            self.radius = 20
            self.speed *= 0.7
            
    def update(self, dt, screen_width, screen_height):
        """Update enemy state"""
        # Simple AI movement
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Bounce off screen edges horizontally
        if self.x <= self.radius or self.x >= screen_width - self.radius:
            self.vx = -self.vx
            self.x = max(self.radius, min(screen_width - self.radius, self.x))
        
        # Don't bounce off top - just keep moving down
        # Remove enemies that go off bottom of screen (handled in game.py)
            
        # Shooting
        self.shoot_cooldown -= dt
        if self.shoot_cooldown <= 0:
            self.shoot()
            self.shoot_cooldown = self.shoot_delay
            
    def shoot(self):
        """Create a bullet"""
        from .bullet import Bullet
        # Shoot towards player (simplified - shoots down)
        bullet = Bullet(self.x, self.y + 20, 0, 200, "enemy")
        self.bullets.append(bullet)
        
    def take_damage(self, damage):
        """Take damage"""
        self.health -= damage
        return self.health <= 0
        
    def get_bullets(self):
        """Get bullets to add to game"""
        bullets = self.bullets.copy()
        self.bullets.clear()
        return bullets
        
    def render(self, screen):
        """Render the enemy ship"""
        # Draw ship body based on type
        if self.type == "basic":
            color = (255, 100, 100)
            points = [
                (self.x, self.y + 15),
                (self.x - 12, self.y - 10),
                (self.x - 3, self.y - 5),
                (self.x + 3, self.y - 5),
                (self.x + 12, self.y - 10)
            ]
        elif self.type == "fast":
            color = (255, 255, 100)
            points = [
                (self.x, self.y + 12),
                (self.x - 8, self.y - 8),
                (self.x - 2, self.y - 3),
                (self.x + 2, self.y - 3),
                (self.x + 8, self.y - 8)
            ]
        else:  # heavy
            color = (255, 50, 50)
            points = [
                (self.x, self.y + 20),
                (self.x - 18, self.y - 12),
                (self.x - 5, self.y - 7),
                (self.x + 5, self.y - 7),
                (self.x + 18, self.y - 12)
            ]
            
        pygame.draw.polygon(screen, color, points)
        
        # Draw health bar for heavy enemies
        if self.type == "heavy" and self.health < 2:
            bar_width = 30
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - 25
            
            # Background
            pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            
            # Health
            health_width = int(bar_width * (self.health / 2))
            pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, health_width, bar_height))
