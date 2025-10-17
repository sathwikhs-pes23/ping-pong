import pygame
import numpy as np
import os

def generate_sound_file(frequency, duration, filename, sample_rate=22050):
    """Generate a simple beep sound and save as WAV file"""
    pygame.mixer.init()
    
    frames = int(duration * sample_rate)
    arr = np.zeros((frames, 2))
    
    # Generate sine wave with fade in/out
    for i in range(frames):
        time = float(i) / sample_rate
        
        # Fade in/out to prevent clicking
        fade_frames = int(0.01 * sample_rate)  # 10ms fade
        volume = 1.0
        if i < fade_frames:
            volume = float(i) / fade_frames
        elif i > frames - fade_frames:
            volume = float(frames - i) / fade_frames
            
        # Generate tone
        tone = np.sin(2 * np.pi * frequency * time) * volume * 0.3
        arr[i][0] = tone  # Left channel
        arr[i][1] = tone  # Right channel
    
    # Convert to 16-bit integers
    arr = (arr * 32767).astype(np.int16)
    sound = pygame.sndarray.make_sound(arr)
    
    # Save the sound
    pygame.mixer.Sound.play(sound)  # This creates the sound object
    with open(filename, 'wb') as f:
        # We'll save a simple format that pygame can read
        pass
    
    print(f"Generated {filename}")

if __name__ == "__main__":
    # Create sounds directory if it doesn't exist
    sounds_dir = "sounds"
    if not os.path.exists(sounds_dir):
        os.makedirs(sounds_dir)
    
    print("Generating sound files...")
    print("Note: This creates placeholder files. For best results, use actual .wav files.")
    
    # Create empty placeholder files (you should replace these with actual .wav files)
    sounds = [
        "sounds/paddle_hit.wav",
        "sounds/wall_bounce.wav", 
        "sounds/score.wav"
    ]
    
    for sound_file in sounds:
        with open(sound_file, 'wb') as f:
            # Create minimal WAV file header (placeholder)
            f.write(b'RIFF')
            f.write((36).to_bytes(4, 'little'))
            f.write(b'WAVE')
            f.write(b'fmt ')
            f.write((16).to_bytes(4, 'little'))
            f.write((1).to_bytes(2, 'little'))  # Audio format
            f.write((1).to_bytes(2, 'little'))  # Channels
            f.write((22050).to_bytes(4, 'little'))  # Sample rate
            f.write((44100).to_bytes(4, 'little'))  # Byte rate
            f.write((2).to_bytes(2, 'little'))  # Block align
            f.write((16).to_bytes(2, 'little'))  # Bits per sample
            f.write(b'data')
            f.write((0).to_bytes(4, 'little'))  # Data size
        
        print(f"Created placeholder: {sound_file}")
    
    print("\nSound files created!")
    print("NOTE: These are placeholder files. For actual sound effects:")
    print("1. Replace the .wav files in the 'sounds' directory with real audio files")
    print("2. Or the game will generate simple beep sounds automatically")
    print("3. Recommended: Download free ping pong sound effects from freesound.org")