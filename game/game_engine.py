#!/usr/bin/env python3
"""
Game Engine Module

Core game logic for Ping Pong including:
- Game state management (playing, game over, replay menu)
- Match type handling (Best of series vs First to score)
- Sound system with distinct audio effects
- Professional collision detection and physics
- AI opponent logic

Classes:
    GameEngine: Main game controller managing all game systems
"""

import pygame
import numpy as np
import os
from .paddle import Paddle
from .ball import Ball

# UI Colors
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 100, 100)
COLOR_GREEN = (100, 255, 100)

# Game Constants
PADDLE_WIDTH = 10
PADDLE_HEIGHT = 100
BALL_SIZE = 7
FONT_SIZE_NORMAL = 30
FONT_SIZE_LARGE = 60
SOUND_COLLISION_COOLDOWN = 100  # milliseconds

class GameEngine:
    """
    Main game engine managing all game systems and state.
    
    Handles game logic, rendering, sound effects, collision detection,
    and user input for a complete Ping Pong experience.
    
    Attributes:
        width (int): Screen width in pixels
        height (int): Screen height in pixels  
        game_state (str): Current state - "playing", "game_over", "replay_menu"
        match_mode (str): Match type - "first_to" or "best_of"
        sounds_enabled (bool): Whether sound effects are active
    """
    
    def __init__(self, width, height):
        """
        Initialize the game engine with screen dimensions.
        
        Args:
            width (int): Screen width in pixels
            height (int): Screen height in pixels
        """
        # Screen dimensions
        self.width = width
        self.height = height
        
        # Game objects
        self.player = Paddle(10, height // 2 - PADDLE_HEIGHT // 2, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.ai = Paddle(width - PADDLE_WIDTH - 10, height // 2 - PADDLE_HEIGHT // 2, 
                        PADDLE_WIDTH, PADDLE_HEIGHT)
        self.ball = Ball(width // 2, height // 2, BALL_SIZE, BALL_SIZE, 
                        width, height, self.handle_sound_event)

        # Game state
        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", FONT_SIZE_NORMAL)
        self.big_font = pygame.font.SysFont("Arial", FONT_SIZE_LARGE)
        
        # Game state management
        self.game_state = "playing"  # "playing", "game_over", or "replay_menu"
        self.winner = None
        self.game_over_time = 0
        self.winning_score = 5
        self.match_type = "First to 5"  # Track current match type
        self.match_mode = "first_to"  # "first_to" or "best_of"
        
        # Sound effects
        self.sounds_enabled = True
        self.sound_channels = {}  # Track sound channels to prevent overlapping
        self.sound_debug = False  # Set to True for sound timing debug info
        self.load_sounds()

    def generate_paddle_hit_sound(self, sample_rate=22050):
        """Generate a distinct paddle hit sound - quick ping with harmonics"""
        try:
            duration = 0.08
            frames = int(duration * sample_rate)
            arr = np.zeros((frames, 2))
            
            for i in range(frames):
                time = float(i) / sample_rate
                # Quick fade envelope
                envelope = np.exp(-time * 15)  # Fast decay
                
                # Fundamental + harmonics for richer sound
                fundamental = np.sin(2 * np.pi * 800 * time) * envelope * 0.4
                harmonic1 = np.sin(2 * np.pi * 1600 * time) * envelope * 0.2
                harmonic2 = np.sin(2 * np.pi * 2400 * time) * envelope * 0.1
                
                tone = fundamental + harmonic1 + harmonic2
                arr[i][0] = tone
                arr[i][1] = tone
            
            arr = (arr * 32767).astype(np.int16)
            return pygame.sndarray.make_sound(arr)
        except:
            return None

    def generate_wall_bounce_sound(self, sample_rate=22050):
        """Generate a distinct wall bounce sound - deeper thump"""
        try:
            duration = 0.06
            frames = int(duration * sample_rate)
            arr = np.zeros((frames, 2))
            
            for i in range(frames):
                time = float(i) / sample_rate
                # Sharp attack, quick decay
                envelope = np.exp(-time * 25) if time < 0.01 else np.exp(-time * 8)
                
                # Lower frequency for wall impact
                tone = np.sin(2 * np.pi * 300 * time) * envelope * 0.5
                # Add some noise for impact effect
                noise = (np.random.random() - 0.5) * envelope * 0.1
                
                combined = tone + noise
                arr[i][0] = combined
                arr[i][1] = combined
            
            arr = (arr * 32767).astype(np.int16)
            return pygame.sndarray.make_sound(arr)
        except:
            return None

    def generate_score_sound(self, sample_rate=22050):
        """Generate a distinct scoring sound - ascending chime"""
        try:
            duration = 0.4
            frames = int(duration * sample_rate)
            arr = np.zeros((frames, 2))
            
            # Two-tone ascending chime
            tone1_end = int(frames * 0.5)
            
            for i in range(frames):
                time = float(i) / sample_rate
                envelope = np.exp(-time * 2)  # Slower decay for scoring
                
                if i < tone1_end:
                    # First tone - C note
                    tone = np.sin(2 * np.pi * 523 * time) * envelope * 0.3
                else:
                    # Second tone - E note (harmony)
                    tone = np.sin(2 * np.pi * 659 * time) * envelope * 0.3
                
                arr[i][0] = tone
                arr[i][1] = tone
            
            arr = (arr * 32767).astype(np.int16)
            return pygame.sndarray.make_sound(arr)
        except:
            return None

    def generate_game_win_sound(self, sample_rate=22050):
        """Generate a victory fanfare sound"""
        try:
            duration = 0.8
            frames = int(duration * sample_rate)
            arr = np.zeros((frames, 2))
            
            # Victory chord progression
            for i in range(frames):
                time = float(i) / sample_rate
                envelope = np.exp(-time * 1.5)  # Long sustain
                
                # Triumphant chord (C major)
                c_note = np.sin(2 * np.pi * 523 * time) * envelope * 0.2  # C
                e_note = np.sin(2 * np.pi * 659 * time) * envelope * 0.2  # E  
                g_note = np.sin(2 * np.pi * 784 * time) * envelope * 0.2  # G
                
                tone = c_note + e_note + g_note
                arr[i][0] = tone
                arr[i][1] = tone
            
            arr = (arr * 32767).astype(np.int16)
            return pygame.sndarray.make_sound(arr)
        except:
            return None

    def load_sounds(self):
        """Load or generate sound effects"""
        try:
            # Try to load .wav files first, if they exist
            import os
            sounds_dir = os.path.join(os.path.dirname(__file__), '..', 'sounds')
            
            # Check for existing sound files
            paddle_hit_path = os.path.join(sounds_dir, 'paddle_hit.wav')
            wall_bounce_path = os.path.join(sounds_dir, 'wall_bounce.wav')
            score_path = os.path.join(sounds_dir, 'score.wav')
            game_win_path = os.path.join(sounds_dir, 'game_win.wav')
            
            # Load or generate paddle hit sound
            if os.path.exists(paddle_hit_path):
                self.paddle_hit_sound = pygame.mixer.Sound(paddle_hit_path)
            else:
                self.paddle_hit_sound = self.generate_paddle_hit_sound()
                
            # Load or generate wall bounce sound  
            if os.path.exists(wall_bounce_path):
                self.wall_bounce_sound = pygame.mixer.Sound(wall_bounce_path)
            else:
                self.wall_bounce_sound = self.generate_wall_bounce_sound()
                
            # Load or generate score sound
            if os.path.exists(score_path):
                self.score_sound = pygame.mixer.Sound(score_path)
            else:
                self.score_sound = self.generate_score_sound()
            
            # Load or generate game win sound
            if os.path.exists(game_win_path):
                self.game_win_sound = pygame.mixer.Sound(game_win_path)
            else:
                self.game_win_sound = self.generate_game_win_sound()
                
            # Initialize sound channels for overlap prevention
            self.sound_channels = {
                'paddle': None,
                'wall': None, 
                'score': None,
                'win': None
            }
                
        except Exception as e:
            print(f"Could not load sounds: {e}")
            self.sounds_enabled = False
            self.paddle_hit_sound = None
            self.wall_bounce_sound = None
            self.score_sound = None
            self.game_win_sound = None

    def play_sound(self, sound, channel_name, stop_previous=True):
        """Play a sound effect with channel management to prevent overlapping"""
        if not self.sounds_enabled or sound is None:
            return
            
        try:
            # Stop previous sound in this channel if requested
            if stop_previous and self.sound_channels.get(channel_name):
                self.sound_channels[channel_name].stop()
            
            # Play the new sound and store the channel
            channel = sound.play()
            if channel:
                self.sound_channels[channel_name] = channel
                
        except Exception as e:
            # Silently handle sound playback errors
            pass

    def handle_sound_event(self, event_type):
        """Handle sound events from game objects with precise timing"""
        if self.sound_debug:
            print(f"Sound event: {event_type} at frame {pygame.time.get_ticks()}")
            
        if event_type == "paddle_hit":
            # Paddle hits have highest priority - interrupt everything except victory
            if not (self.sound_channels.get('win') and self.sound_channels['win'].get_busy()):
                self.play_sound(self.paddle_hit_sound, 'paddle', stop_previous=True)
                
        elif event_type == "wall_bounce":
            # Wall bounces have medium priority - don't interrupt paddle hits or victory
            paddle_busy = self.sound_channels.get('paddle') and self.sound_channels['paddle'].get_busy()
            win_busy = self.sound_channels.get('win') and self.sound_channels['win'].get_busy()
            
            if not paddle_busy and not win_busy:
                self.play_sound(self.wall_bounce_sound, 'wall', stop_previous=True)
                
        elif event_type == "score":
            # Scoring sounds have high priority - stop gameplay sounds but not victory
            if not (self.sound_channels.get('win') and self.sound_channels['win'].get_busy()):
                # Stop gameplay sounds only
                for channel_name in ['paddle', 'wall']:
                    channel = self.sound_channels.get(channel_name)
                    if channel and channel.get_busy():
                        channel.stop()
                self.play_sound(self.score_sound, 'score', stop_previous=False)
                
        elif event_type == "game_win":
            # Victory sound has absolute highest priority - stop everything
            for channel in self.sound_channels.values():
                if channel and channel.get_busy():
                    channel.stop()
            self.play_sound(self.game_win_sound, 'win', stop_previous=False)

    def handle_input(self, events=None):
        keys = pygame.key.get_pressed()
        
        # Handle player movement during gameplay (continuous keys)
        if self.game_state == "playing":
            if keys[pygame.K_w]:
                self.player.move(-10, self.height)
            if keys[pygame.K_s]:
                self.player.move(10, self.height)
        
        # Handle replay menu input (discrete key presses)
        elif self.game_state == "replay_menu" and events:
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.start_new_match(2, "best_of")  # Best of 3: first to 2 wins
                    elif event.key == pygame.K_2:
                        self.start_new_match(3, "best_of")  # Best of 5: first to 3 wins
                    elif event.key == pygame.K_3:
                        self.start_new_match(4, "best_of")  # Best of 7: first to 4 wins
                    elif event.key == pygame.K_5:
                        self.start_new_match(5, "first_to")  # First to 5
                    elif event.key == pygame.K_m:
                        self.sounds_enabled = not self.sounds_enabled  # Toggle sound
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        exit()

    def check_game_over(self):
        """Check if either player has won based on the match mode"""
        game_over = False
        
        if self.match_mode == "first_to":
            # First to X: whoever reaches X points first wins
            if self.player_score >= self.winning_score:
                self.winner = "Player"
                game_over = True
            elif self.ai_score >= self.winning_score:
                self.winner = "AI"
                game_over = True
                
        else:  # best_of mode
            # Best of X: whoever wins majority of games wins
            # For "Best of 3", first to 2 wins
            # For "Best of 5", first to 3 wins
            # For "Best of 7", first to 4 wins
            if self.player_score >= self.winning_score:
                self.winner = "Player"
                game_over = True
            elif self.ai_score >= self.winning_score:
                self.winner = "AI"
                game_over = True
        
        if game_over:
            self.game_state = "game_over"
            self.game_over_time = pygame.time.get_ticks()
            # Play victory sound immediately when game ends
            self.handle_sound_event("game_win")

    def start_new_match(self, winning_score, match_mode="best_of"):
        """Start a new match with the specified winning score and mode"""
        self.winning_score = winning_score
        self.match_mode = match_mode
        self.player_score = 0
        self.ai_score = 0
        self.game_state = "playing"
        self.winner = None
        
        # Recreate ball with sound callback to ensure it has the latest callback
        self.ball = Ball(self.width // 2, self.height // 2, 7, 7, self.width, self.height, self.handle_sound_event)
        
        # Update match type for display
        if match_mode == "best_of":
            if winning_score == 2:
                self.match_type = "Best of 3"
            elif winning_score == 3:
                self.match_type = "Best of 5"
            elif winning_score == 4:
                self.match_type = "Best of 7"
        else:  # first_to mode
            self.match_type = f"First to {winning_score}"

    def update(self):
        if self.game_state == "playing":
            self.ball.move()
            self.ball.check_collision(self.player, self.ai)

            if self.ball.x <= 0:
                self.ai_score += 1
                self.handle_sound_event("score")  # AI scores
                self.ball.reset()
                self.check_game_over()  # Check for game over after scoring
            elif self.ball.x >= self.width:
                self.player_score += 1
                self.handle_sound_event("score")  # Player scores
                self.ball.reset()
                self.check_game_over()  # Check for game over after scoring

            self.ai.auto_track(self.ball, self.height)
        
        elif self.game_state == "game_over":
            # Show game over screen for 3 seconds, then show replay menu
            current_time = pygame.time.get_ticks()
            if current_time - self.game_over_time > 3000:  # 3 seconds delay
                self.game_state = "replay_menu"

    def render(self, screen):
        if self.game_state == "playing":
            # Draw paddles and ball
            pygame.draw.rect(screen, COLOR_WHITE, self.player.rect())
            pygame.draw.rect(screen, COLOR_WHITE, self.ai.rect())
            pygame.draw.ellipse(screen, COLOR_WHITE, self.ball.rect())
            pygame.draw.aaline(screen, COLOR_WHITE, (self.width//2, 0), (self.width//2, self.height))

            # Draw score
            player_text = self.font.render(str(self.player_score), True, COLOR_WHITE)
            ai_text = self.font.render(str(self.ai_score), True, COLOR_WHITE)
            screen.blit(player_text, (self.width//4, 20))
            screen.blit(ai_text, (self.width * 3//4, 20))
            
            # Draw match type
            match_text = pygame.font.SysFont("Arial", 20).render(self.match_type, True, COLOR_WHITE)
            match_rect = match_text.get_rect(center=(self.width//2, 20))
            screen.blit(match_text, match_rect)
            
        elif self.game_state == "game_over":
            # Draw final game state (paddles, ball, scores)
            pygame.draw.rect(screen, COLOR_WHITE, self.player.rect())
            pygame.draw.rect(screen, COLOR_WHITE, self.ai.rect())
            pygame.draw.ellipse(screen, COLOR_WHITE, self.ball.rect())
            pygame.draw.aaline(screen, COLOR_WHITE, (self.width//2, 0), (self.width//2, self.height))

            # Draw final scores
            player_text = self.font.render(str(self.player_score), True, COLOR_WHITE)
            ai_text = self.font.render(str(self.ai_score), True, COLOR_WHITE)
            screen.blit(player_text, (self.width//4, 20))
            screen.blit(ai_text, (self.width * 3//4, 20))
            
            # Draw game over message
            winner_color = COLOR_GREEN if self.winner == "Player" else COLOR_RED
            winner_text = self.big_font.render(f"{self.winner} Wins!", True, winner_color)
            winner_rect = winner_text.get_rect(center=(self.width//2, self.height//2))
            screen.blit(winner_text, winner_rect)
            
            # Draw match type and final score
            match_info_text = self.font.render(f"{self.match_type} - Final Score: {self.player_score} - {self.ai_score}", True, COLOR_WHITE)
            match_info_rect = match_info_text.get_rect(center=(self.width//2, self.height//2 + 80))
            screen.blit(match_info_text, match_info_rect)
            
            # Draw transition message
            subtitle_text = self.font.render("Showing options in 3 seconds...", True, COLOR_WHITE)
            subtitle_rect = subtitle_text.get_rect(center=(self.width//2, self.height//2 + 120))
            screen.blit(subtitle_text, subtitle_rect)
            
        elif self.game_state == "replay_menu":
            # Draw replay menu
            self.render_replay_menu(screen)

    def render_replay_menu(self, screen):
        """Render the replay options menu"""
        # Title
        title_text = self.big_font.render("Play Again?", True, COLOR_WHITE)
        title_rect = title_text.get_rect(center=(self.width//2, 120))
        screen.blit(title_text, title_rect)
        
        # Current match info
        current_match_text = self.font.render(f"Previous Match: {self.match_type}", True, COLOR_WHITE)
        current_match_rect = current_match_text.get_rect(center=(self.width//2, 160))
        screen.blit(current_match_text, current_match_rect)
        
        # Section headers and options
        options_y = 220
        spacing = 40
        
        # Best of series header
        best_of_header = pygame.font.SysFont("Arial", 24).render("Best of Series:", True, COLOR_WHITE)
        best_of_rect = best_of_header.get_rect(center=(self.width//2, options_y))
        screen.blit(best_of_header, best_of_rect)
        
        # Best of options
        option1_text = self.font.render("Press 1 - Best of 3 (First to 2)", True, COLOR_GREEN)
        option1_rect = option1_text.get_rect(center=(self.width//2, options_y + spacing))
        screen.blit(option1_text, option1_rect)
        
        option2_text = self.font.render("Press 2 - Best of 5 (First to 3)", True, COLOR_GREEN)
        option2_rect = option2_text.get_rect(center=(self.width//2, options_y + spacing * 2))
        screen.blit(option2_text, option2_rect)
        
        option3_text = self.font.render("Press 3 - Best of 7 (First to 4)", True, COLOR_GREEN)
        option3_rect = option3_text.get_rect(center=(self.width//2, options_y + spacing * 3))
        screen.blit(option3_text, option3_rect)
        
        # First to series header
        first_to_header = pygame.font.SysFont("Arial", 24).render("First to Score:", True, COLOR_WHITE)
        first_to_rect = first_to_header.get_rect(center=(self.width//2, options_y + spacing * 4.5))
        screen.blit(first_to_header, first_to_rect)
        
        # First to 5 option
        option4_text = self.font.render("Press 5 - First to 5 Points", True, COLOR_GREEN)
        option4_rect = option4_text.get_rect(center=(self.width//2, options_y + spacing * 5.5))
        screen.blit(option4_text, option4_rect)
        
        # Sound toggle option
        sound_status = "ON" if self.sounds_enabled else "OFF"
        sound_color = COLOR_GREEN if self.sounds_enabled else COLOR_RED
        sound_text = self.font.render(f"Press M - Sound: {sound_status}", True, sound_color)
        sound_rect = sound_text.get_rect(center=(self.width//2, options_y + spacing * 7))
        screen.blit(sound_text, sound_rect)
        
        # Exit option
        exit_text = self.font.render("Press ESC - Exit Game", True, COLOR_RED)
        exit_rect = exit_text.get_rect(center=(self.width//2, options_y + spacing * 8))
        screen.blit(exit_text, exit_rect)
        
        # Instructions
        instruction_text = pygame.font.SysFont("Arial", 18).render("Choose your match type!", True, COLOR_WHITE)
        instruction_rect = instruction_text.get_rect(center=(self.width//2, self.height - 30))
        screen.blit(instruction_text, instruction_rect)
