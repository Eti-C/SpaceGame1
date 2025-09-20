#!/usr/bin/env python3
"""
Space Battle Game - Main Entry Point
A 2D space shooter with single player and online multiplayer modes.
"""

import pygame
import sys
from src.game import Game
from src.menu import MainMenu
from src.multiplayer_menu import MultiplayerMenu
from src.name_input import NameInput

def main():
    """Main game loop"""
    pygame.init()
    
    # Set up display
    screen_width = 1200
    screen_height = 800
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Space Battle Game")
    
    clock = pygame.time.Clock()
    
    # Initialize game components
    game = Game(screen_width, screen_height)
    menu = MainMenu(screen_width, screen_height)
    multiplayer_menu = MultiplayerMenu(screen_width, screen_height)
    name_input = NameInput(screen_width, screen_height)
    
    current_state = "menu"  # menu, single_player, multiplayer, multiplayer_menu, name_input
    player_name = "Player"
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # Delta time in seconds
        
        events = []
        for event in pygame.event.get():
            events.append(event)
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if current_state in ["single_player", "multiplayer"]:
                        current_state = "menu"
                    else:
                        running = False
        
        # Update current state
        if current_state == "menu":
            menu.update(dt)
            action = menu.handle_input(events)
            if action == "single_player":
                current_state = "single_player"
                game.start_single_player()
            elif action == "multiplayer_menu":
                current_state = "multiplayer_menu"
            elif action == "quit":
                running = False
        elif current_state == "multiplayer_menu":
            multiplayer_menu.update(dt)
            action = multiplayer_menu.handle_input(events)
            if action == "back":
                current_state = "menu"
            elif action and action[0] == "host":
                current_state = "name_input"
                name_input.name = ""
                name_input.inputting = True
            elif action and action[0] == "join":
                current_state = "name_input"
                name_input.name = ""
                name_input.inputting = True
                # Store the server IP for later use
                game.server_ip = action[1]
        elif current_state == "name_input":
            name_input.update(dt)
            name = name_input.handle_input(events)
            if name:
                player_name = name
                # Check if we were joining or hosting
                if hasattr(game, 'server_ip'):
                    # We were joining
                    current_state = "multiplayer"
                    game.start_multiplayer(host=False, server_ip=game.server_ip, player_name=player_name)
                    delattr(game, 'server_ip')
                else:
                    # We were hosting
                    current_state = "multiplayer"
                    game.start_multiplayer(host=True, player_name=player_name)
        elif current_state == "single_player":
            game.update(dt, "single_player")
            if game.is_game_over():
                current_state = "menu"
        elif current_state == "multiplayer":
            game.update(dt, "multiplayer")
            if game.is_game_over():
                current_state = "menu"
        
        # Render
        screen.fill((0, 0, 0))  # Black background
        
        if current_state == "menu":
            menu.render(screen)
        elif current_state == "multiplayer_menu":
            multiplayer_menu.render(screen)
        elif current_state == "name_input":
            name_input.render(screen)
        else:
            game.render(screen)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
