"""
Player name input system
"""

import pygame

class NameInput:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.name = ""
        self.inputting = True
        self.cursor_blink = 0
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
    def update(self, dt):
        """Update name input state"""
        self.cursor_blink += dt
        if self.cursor_blink >= 1.0:
            self.cursor_blink = 0
            
    def handle_input(self, events):
        """Handle name input and return when done"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if self.name.strip():
                        return self.name.strip()
                    else:
                        return "Player"  # Default name
                elif event.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
                else:
                    # Add character to name input
                    if len(self.name) < 15:  # Limit name length
                        self.name += event.unicode
                        
        return None
        
    def render(self, screen):
        """Render the name input screen"""
        # Draw background
        screen.fill((0, 0, 20))  # Dark blue background
        
        # Draw stars
        self.draw_stars(screen)
        
        # Draw title
        title_text = self.font_large.render("ENTER YOUR NAME", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.width//2, 200))
        screen.blit(title_text, title_rect)
        
        # Draw input box
        input_text = self.font_medium.render(self.name, True, (255, 255, 255))
        if self.cursor_blink < 0.5:
            input_text = self.font_medium.render(self.name + "|", True, (255, 255, 255))
        
        input_rect = input_text.get_rect(center=(self.width//2, 300))
        screen.blit(input_text, input_rect)
        
        # Draw instructions
        instructions = [
            "Type your player name",
            "Press ENTER to continue",
            "Maximum 15 characters"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_text = self.font_small.render(instruction, True, (150, 150, 150))
            inst_rect = inst_text.get_rect(center=(self.width//2, 400 + i * 30))
            screen.blit(inst_text, inst_rect)
            
    def draw_stars(self, screen):
        """Draw animated starfield background"""
        for i in range(50):
            x = (i * 37) % self.width
            y = (i * 23) % self.height
            brightness = (i * 7) % 255
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (x, y), 1)
