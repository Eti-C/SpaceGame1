"""
Main menu system
"""

import pygame

class MainMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.selected_option = 0
        self.options = [
            "Single Player",
            "Multiplayer", 
            "Quit"
        ]
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
    def update(self, dt):
        """Update menu state"""
        pass
        
    def handle_input(self, events):
        """Handle menu input and return selected action"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return self.get_selected_action()
                    
        return None
        
    def get_selected_action(self):
        """Get the action for the currently selected option"""
        if self.selected_option == 0:
            return "single_player"
        elif self.selected_option == 1:
            return "multiplayer_menu"
        elif self.selected_option == 2:
            return "quit"
        return None
        
    def render(self, screen):
        """Render the main menu"""
        # Draw background
        screen.fill((0, 0, 20))  # Dark blue background
        
        # Draw stars
        self.draw_stars(screen)
        
        # Draw title
        title_text = self.font_large.render("SPACE BATTLE", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.width//2, 150))
        screen.blit(title_text, title_rect)
        
        # Draw subtitle
        subtitle_text = self.font_medium.render("Choose Your Mode", True, (200, 200, 255))
        subtitle_rect = subtitle_text.get_rect(center=(self.width//2, 200))
        screen.blit(subtitle_text, subtitle_rect)
        
        # Draw menu options
        for i, option in enumerate(self.options):
            color = (255, 255, 0) if i == self.selected_option else (255, 255, 255)
            option_text = self.font_medium.render(option, True, color)
            option_rect = option_text.get_rect(center=(self.width//2, 300 + i * 80))
            screen.blit(option_text, option_rect)
            
        # Draw instructions
        instructions = [
            "Use ARROW KEYS to navigate",
            "Press ENTER or SPACE to select",
            "Press ESC to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_text = self.font_small.render(instruction, True, (150, 150, 150))
            inst_rect = inst_text.get_rect(center=(self.width//2, 550 + i * 30))
            screen.blit(inst_text, inst_rect)
            
    def draw_stars(self, screen):
        """Draw animated starfield background"""
        for i in range(50):
            x = (i * 37) % self.width
            y = (i * 23) % self.height
            brightness = (i * 7) % 255
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (x, y), 1)
