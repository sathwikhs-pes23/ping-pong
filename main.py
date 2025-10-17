#!/usr/bin/env python3
"""
Ping Pong Game - Main Entry Point

A real-time Ping Pong game built with Pygame featuring:
- Robust collision detection
- Multiple match types (Best of series, First to score)
- Professional sound effects
- AI opponent with intelligent tracking
- Comprehensive replay system

Author: GitHub Copilot & User Collaboration
Repository: https://github.com/sathwikhs-pes23/ping-pong
"""

import pygame
import sys
from game.game_engine import GameEngine

# Game Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GAME_TITLE = "Ping Pong - Professional Edition"
TARGET_FPS = 60

# Colors
COLOR_BLACK = (0, 0, 0)


def initialize_pygame():
    """Initialize Pygame and sound systems"""
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(GAME_TITLE)
    clock = pygame.time.Clock()
    
    return screen, clock


def main():
    """Main game loop"""
    try:
        # Initialize game systems
        screen, clock = initialize_pygame()
        engine = GameEngine(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        print(f"🏓 {GAME_TITLE} Started")
        print("Controls: W/S keys to move paddle, M to toggle sound in menu")
        
        running = True
        while running:
            # Handle events
            events = []
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                events.append(event)
            
            # Update game state
            engine.handle_input(events)
            engine.update()
            
            # Render frame
            screen.fill(COLOR_BLACK)
            engine.render(screen)
            pygame.display.flip()
            
            # Maintain target FPS
            clock.tick(TARGET_FPS)
        
    except Exception as e:
        print(f"❌ Game Error: {e}")
        return 1
    
    finally:
        pygame.quit()
        print("🏓 Game Closed Successfully")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
