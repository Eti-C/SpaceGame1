"""
Bullet class for projectiles
"""

import pygame

class Bullet:
    def __init__(self, x, y, vx, vy, owner):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = 3
        self.owner = owner  # "player" or "enemy"
        self.damage = 1
        
    def update(self, dt):
        """Update bullet position"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        
    def render(self, screen):
        """Render the bullet"""
        if self.owner == "player":
            color = (0, 255, 255)  # Cyan for player bullets
        else:
            color = (255, 100, 100)  # Red for enemy bullets
            
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
