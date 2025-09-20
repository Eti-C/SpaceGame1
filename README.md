# Space Battle Game

A 2D space shooter game built with Python and Pygame, featuring both single-player and online multiplayer modes.

## Features

- **Single Player Mode**: Fight against AI enemies with increasing difficulty
- **Online Multiplayer Mode**: Play with friends over the network
- **Multiple Enemy Types**: Basic, Fast, and Heavy enemies with different behaviors
- **Smooth Controls**: WASD or Arrow keys for movement, Space to shoot
- **Particle Effects**: Explosions and visual feedback
- **Health System**: Take damage and manage your health
- **Scoring System**: Earn points by destroying enemies

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

1. Start the game:
   ```bash
   python main.py
   ```

2. Use the main menu to select your game mode:
   - **Single Player**: Play against AI enemies
   - **Online Multiplayer**: Host or join a multiplayer game

## Controls

- **Movement**: WASD or Arrow Keys
- **Shoot**: Spacebar
- **Menu Navigation**: Arrow Keys + Enter/Space
- **Return to Menu**: Escape

## Multiplayer Setup

### Hosting a Game
1. Select "Online Multiplayer" from the main menu
2. The game will automatically start hosting on port 5555
3. Share your IP address with other players

### Joining a Game
1. The game will attempt to connect to a local server
2. For remote connections, modify the connection code in `src/network.py`

## Game Modes

### Single Player
- Fight waves of AI enemies
- Three enemy types: Basic (red), Fast (yellow), Heavy (red, more health)
- Enemies spawn from the top of the screen
- Survive as long as possible and achieve a high score

### Multiplayer
- Real-time multiplayer combat
- Each player controls their own ship
- Bullets and collisions are synchronized across all players
- Last player standing wins

## Technical Details

- Built with Python 3.7+ and Pygame 2.5.2
- Object-oriented design with separate classes for Player, Enemy, Bullet, etc.
- Network communication using TCP sockets
- 60 FPS game loop with delta time
- Collision detection using distance-based circle collision

## File Structure

```
space_battle_game/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── src/
    ├── __init__.py
    ├── game.py            # Main game logic and state management
    ├── player.py          # Player ship class
    ├── enemy.py           # Enemy AI and behavior
    ├── bullet.py          # Projectile system
    ├── menu.py            # Main menu and UI
    └── network.py         # Multiplayer networking
```

## Future Enhancements

- Power-ups and special weapons
- Different ship types with unique abilities
- Sound effects and background music
- More complex enemy AI patterns
- Lobby system for multiplayer
- Persistent high scores
- Customizable controls

## Troubleshooting

- **Game won't start**: Make sure you have Python 3.7+ and all dependencies installed
- **Multiplayer not working**: Check firewall settings and ensure port 5555 is open
- **Performance issues**: Try reducing the number of particles or enemies in the code

Enjoy the game!
