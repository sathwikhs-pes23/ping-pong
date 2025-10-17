#!/usr/bin/env python3
"""
Ball Module

Handles ball physics, movement, collision detection, and sound triggering.

Classes:
    Ball: Game ball with realistic physics and audio feedback
"""

import pygame
import random

# Ball Physics Constants
INITIAL_SPEED_X = 5
INITIAL_SPEED_Y_RANGE = (-3, 3)
MAX_VELOCITY_Y = 8
COLLISION_COOLDOWN_MS = 100


class Ball:
    """
    Game ball with physics, collision detection, and sound effects.
    
    Handles ball movement, collision with paddles/walls, and triggers
    appropriate sound events through callback system.
    """
    
    def __init__(self, x, y, width, height, screen_width, screen_height, sound_callback=None):
        """
        Initialize ball with position, dimensions, and sound callback.
        
        Args:
            x (int): Initial X position
            y (int): Initial Y position  
            width (int): Ball width
            height (int): Ball height
            screen_width (int): Screen boundary width
            screen_height (int): Screen boundary height
            sound_callback (callable): Function to call for sound events
        """
        # Position and dimensions
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Physics
        self.velocity_x = random.choice([-INITIAL_SPEED_X, INITIAL_SPEED_X])
        self.velocity_y = random.randint(*INITIAL_SPEED_Y_RANGE)
        self.last_collision_frame = 0
        
        # Audio system
        self.sound_callback = sound_callback

    def move(self):
        # Store previous position for collision detection
        prev_x = self.x
        prev_y = self.y
        
        # Move ball
        self.x += self.velocity_x
        self.y += self.velocity_y

        # Check wall collisions (top and bottom) - IMMEDIATE sound trigger
        wall_collision = False
        if self.y <= 0 or self.y + self.height >= self.screen_height:
            # Trigger sound IMMEDIATELY when collision is detected
            if self.sound_callback:
                self.sound_callback("wall_bounce")
            
            self.velocity_y *= -1
            wall_collision = True
            
            # Correct position to prevent getting stuck in walls
            if self.y <= 0:
                self.y = 0
            else:
                self.y = self.screen_height - self.height

    def check_collision(self, player, ai):
        current_frame = pygame.time.get_ticks()
        
        # Prevent multiple collisions within cooldown period
        if current_frame - self.last_collision_frame < COLLISION_COOLDOWN_MS:
            return
            
        ball_rect = self.rect()
        
        # Check collision with player paddle (left side)
        if ball_rect.colliderect(player.rect()) and self.velocity_x < 0:
            # Trigger sound IMMEDIATELY when collision is detected (before any processing)
            if self.sound_callback:
                self.sound_callback("paddle_hit")
            
            # Calculate collision point for better physics
            collision_y = (self.y + self.height/2) - (player.y + player.height/2)
            normalized_collision = collision_y / (player.height/2)
            
            # Reverse X velocity and adjust Y based on collision point
            self.velocity_x = abs(self.velocity_x)  # Ensure ball moves right
            self.velocity_y += normalized_collision * 2  # Add spin based on paddle hit location
            
            # Limit velocities to prevent ball from getting too fast
            self.velocity_y = max(-MAX_VELOCITY_Y, min(MAX_VELOCITY_Y, self.velocity_y))
            
            # Position correction - move ball out of paddle
            self.x = player.x + player.width + 1
            self.last_collision_frame = current_frame
            
        # Check collision with AI paddle (right side)
        elif ball_rect.colliderect(ai.rect()) and self.velocity_x > 0:
            # Trigger sound IMMEDIATELY when collision is detected (before any processing)
            if self.sound_callback:
                self.sound_callback("paddle_hit")
            
            # Calculate collision point for better physics
            collision_y = (self.y + self.height/2) - (ai.y + ai.height/2)
            normalized_collision = collision_y / (ai.height/2)
            
            # Reverse X velocity and adjust Y based on collision point
            self.velocity_x = -abs(self.velocity_x)  # Ensure ball moves left
            self.velocity_y += normalized_collision * 2  # Add spin based on paddle hit location
            
            # Limit velocities to prevent ball from getting too fast
            self.velocity_y = max(-MAX_VELOCITY_Y, min(MAX_VELOCITY_Y, self.velocity_y))
            
            # Position correction - move ball out of paddle
            self.x = ai.x - self.width - 1
            self.last_collision_frame = current_frame

    def reset(self):
        self.x = self.original_x
        self.y = self.original_y
        self.velocity_x *= -1
        self.velocity_y = random.choice([-3, 3])

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
