"""
Multiplayer menu for host/join options
"""

import pygame

class MultiplayerMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.selected_option = 0
        self.options = [
            "Host Game",
            "Join Game",
            "Back to Main Menu"
        ]
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.font_tiny = pygame.font.Font(None, 24)
        
        # IP input for joining
        self.ip_input = ""
        self.inputting_ip = False
        self.cursor_blink = 0
        
    def update(self, dt):
        """Update menu state"""
        self.cursor_blink += dt
        if self.cursor_blink >= 1.0:
            self.cursor_blink = 0
            
    def handle_input(self, events):
        """Handle menu input and return selected action"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.inputting_ip:
                    if event.key == pygame.K_RETURN:
                        if self.ip_input.strip():
                            return ("join", self.ip_input.strip())
                        else:
                            return ("join", "localhost")
                    elif event.key == pygame.K_ESCAPE:
                        self.inputting_ip = False
                        self.ip_input = ""
                    elif event.key == pygame.K_BACKSPACE:
                        self.ip_input = self.ip_input[:-1]
                    else:
                        # Add character to IP input
                        if len(self.ip_input) < 15:  # Limit IP length
                            self.ip_input += event.unicode
                else:
                    if event.key == pygame.K_UP:
                        self.selected_option = (self.selected_option - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_option = (self.selected_option + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        return self.get_selected_action()
                    elif event.key == pygame.K_ESCAPE:
                        return "back"
                        
        return None
        
    def get_selected_action(self):
        """Get the action for the currently selected option"""
        if self.selected_option == 0:
            return ("host", None)
        elif self.selected_option == 1:
            self.inputting_ip = True
            self.ip_input = ""
            return None  # Will return join action when IP is entered
        elif self.selected_option == 2:
            return "back"
        return None
        
    def render(self, screen):
        """Render the multiplayer menu"""
        # Draw background
        screen.fill((0, 0, 20))  # Dark blue background
        
        # Draw stars
        self.draw_stars(screen)
        
        # Draw title
        title_text = self.font_large.render("MULTIPLAYER", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.width//2, 150))
        screen.blit(title_text, title_rect)
        
        if not self.inputting_ip:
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
                "Press ESC to go back"
            ]
            
            for i, instruction in enumerate(instructions):
                inst_text = self.font_small.render(instruction, True, (150, 150, 150))
                inst_rect = inst_text.get_rect(center=(self.width//2, 550 + i * 30))
                screen.blit(inst_text, inst_rect)
        else:
            # Draw IP input screen
            ip_text = self.font_medium.render("Enter Server IP:", True, (255, 255, 255))
            ip_rect = ip_text.get_rect(center=(self.width//2, 300))
            screen.blit(ip_text, ip_rect)
            
            # Draw input box
            input_text = self.font_medium.render(self.ip_input, True, (255, 255, 255))
            if self.cursor_blink < 0.5:
                input_text = self.font_medium.render(self.ip_input + "|", True, (255, 255, 255))
            
            input_rect = input_text.get_rect(center=(self.width//2, 350))
            screen.blit(input_text, input_rect)
            
            # Draw instructions
            instructions = [
                "Type the server IP address",
                "Press ENTER to connect",
                "Press ESC to cancel"
            ]
            
            for i, instruction in enumerate(instructions):
                inst_text = self.font_small.render(instruction, True, (150, 150, 150))
                inst_rect = inst_text.get_rect(center=(self.width//2, 450 + i * 30))
                screen.blit(inst_text, inst_rect)
                
    def draw_stars(self, screen):
        """Draw animated starfield background"""
        for i in range(50):
            x = (i * 37) % self.width
            y = (i * 23) % self.height
            brightness = (i * 7) % 255
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (x, y), 1)
