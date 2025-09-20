"""
Sound effects and audio management
"""

import pygame
import os

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.music_volume = 0.5
        self.sound_volume = 0.7
        
        # Initialize pygame mixer
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Create simple sound effects using pygame's built-in sound generation
        self.create_sounds()
        
    def create_sounds(self):
        """Create simple sound effects programmatically"""
        # Shoot sound (simple beep)
        shoot_sound = pygame.sndarray.make_sound(self.generate_tone(440, 0.1))
        self.sounds['shoot'] = shoot_sound
        
        # Explosion sound (noise burst)
        explosion_sound = pygame.sndarray.make_sound(self.generate_noise(0.3))
        self.sounds['explosion'] = explosion_sound
        
        # Enemy hit sound
        hit_sound = pygame.sndarray.make_sound(self.generate_tone(220, 0.2))
        self.sounds['hit'] = hit_sound
        
    def generate_tone(self, frequency, duration):
        """Generate a simple tone"""
        import numpy as np
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            wave = 4096 * np.sin(2 * np.pi * frequency * i / sample_rate)
            arr[i] = [wave, wave]
            
        return arr.astype(np.int16)
        
    def generate_noise(self, duration):
        """Generate noise for explosion sound"""
        import numpy as np
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            noise = np.random.randint(-2048, 2048)
            # Apply envelope to make it sound more like an explosion
            envelope = max(0, 1 - (i / frames) * 2)
            arr[i] = [noise * envelope, noise * envelope]
            
        return arr.astype(np.int16)
        
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            sound.set_volume(self.sound_volume)
            sound.play()
            
    def play_shoot(self):
        """Play shoot sound"""
        self.play_sound('shoot')
        
    def play_explosion(self):
        """Play explosion sound"""
        self.play_sound('explosion')
        
    def play_hit(self):
        """Play hit sound"""
        self.play_sound('hit')
        
    def set_sound_volume(self, volume):
        """Set sound effects volume (0.0 to 1.0)"""
        self.sound_volume = max(0.0, min(1.0, volume))
        
    def set_music_volume(self, volume):
        """Set music volume (0.0 to 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
