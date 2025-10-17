#!/usr/bin/env python3
"""
Ping Pong Game Package

A professional Ping Pong game built with Pygame featuring:
- Realistic physics and collision detection
- Multiple match types (Best of series, First to score)
- Professional sound effects with distinct audio cues
- Intelligent AI opponent
- Comprehensive replay system
- Clean, maintainable codebase

Modules:
    game_engine: Core game logic and state management
    paddle: Player and AI paddle mechanics
    ball: Ball physics and collision detection

Version: 1.0.0
Author: GitHub Copilot & User Collaboration
Repository: https://github.com/sathwikhs-pes23/ping-pong
"""

__version__ = "1.0.0"
__author__ = "GitHub Copilot & User Collaboration" 
__email__ = "sathwikhs-pes23@github.com"

from .game_engine import GameEngine
from .paddle import Paddle  
from .ball import Ball

__all__ = ['GameEngine', 'Paddle', 'Ball']