#!/usr/bin/env python3
"""
Paddle Module

Handles paddle movement, collision boundaries, and AI tracking logic.

Classes:
    Paddle: Player and AI paddle with movement and AI tracking
"""

import pygame

# Paddle Constants
DEFAULT_PADDLE_SPEED = 7


class Paddle:
    """
    Game paddle for player and AI with movement and collision detection.
    
    Provides movement boundaries, collision rectangle, and AI tracking
    functionality for intelligent computer opponent.
    """
    
    def __init__(self, x, y, width, height):
        """
        Initialize paddle with position and dimensions.
        
        Args:
            x (int): X position (left edge)
            y (int): Y position (top edge)
            width (int): Paddle width
            height (int): Paddle height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = DEFAULT_PADDLE_SPEED

    def move(self, dy, screen_height):
        """
        Move paddle vertically within screen boundaries.
        
        Args:
            dy (int): Vertical movement delta (positive = down)
            screen_height (int): Screen height for boundary checking
        """
        self.y += dy
        self.y = max(0, min(self.y, screen_height - self.height))

    def rect(self):
        """
        Get paddle collision rectangle.
        
        Returns:
            pygame.Rect: Rectangle for collision detection
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def auto_track(self, ball, screen_height):
        """
        AI tracking logic to follow ball movement.
        
        Args:
            ball: Ball object to track
            screen_height (int): Screen height for movement boundaries
        """
        # Track ball center vs paddle center for more natural AI
        ball_center = ball.y + ball.height // 2
        paddle_center = self.y + self.height // 2
        
        if ball_center < paddle_center - 10:  # Dead zone for less jittery movement
            self.move(-self.speed, screen_height)
        elif ball_center > paddle_center + 10:
            self.move(self.speed, screen_height)
