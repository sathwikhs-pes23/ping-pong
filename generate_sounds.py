import numpy as np
import pygame
import os

def generate_wav_file(filename, sample_rate, duration, generator_func):
    """Generate a WAV file using a generator function"""
    pygame.mixer.init(frequency=sample_rate, size=-16, channels=2, buffer=1024)
    
    frames = int(duration * sample_rate)
    arr = generator_func(frames, sample_rate, duration)
    
    # Convert to 16-bit integers and ensure proper format
    arr = np.clip(arr, -1.0, 1.0)  # Clamp to valid range
    arr = (arr * 32767).astype(np.int16)
    
    # Create sound and save
    sound = pygame.sndarray.make_sound(arr)
    pygame.mixer.Sound.play(sound)  # Brief play to ensure it works
    
    # Save as WAV file
    pygame.mixer.music.load(filename)  # This doesn't work for saving
    # We'll use a different approach - create the sound array and write manually
    
    # For now, let's create placeholder files and let pygame generate them at runtime
    print(f"Generated sound array for {filename}")
    return arr

def generate_paddle_hit(frames, sample_rate, duration):
    """Generate paddle hit sound - quick harmonic ping"""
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
    
    return arr

def generate_wall_bounce(frames, sample_rate, duration):
    """Generate wall bounce sound - deep thump"""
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
    
    return arr

def generate_score_sound(frames, sample_rate, duration):
    """Generate scoring sound - ascending chime"""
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
    
    return arr

def generate_victory_sound(frames, sample_rate, duration):
    """Generate victory sound - triumphant fanfare"""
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
    
    return arr

def save_wave_file(filename, audio_data, sample_rate):
    """Save audio data as a proper WAV file"""
    import wave
    import struct
    
    # Ensure audio_data is in the right format
    if len(audio_data.shape) == 2:
        # Stereo data
        audio_data = audio_data.flatten()  # Interleave channels
    
    # Convert to bytes
    audio_bytes = b''
    for sample in audio_data:
        # Convert float to 16-bit signed integer
        sample_int = int(sample * 32767) if abs(sample) <= 1.0 else int(32767 if sample > 0 else -32768)
        sample_int = max(-32768, min(32767, sample_int))  # Clamp to valid range
        audio_bytes += struct.pack('<h', sample_int)
    
    # Create WAV file
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(2)  # Stereo
        wav_file.setsampwidth(2)  # 2 bytes per sample (16-bit)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_bytes)

if __name__ == "__main__":
    # Create sounds directory if it doesn't exist
    if not os.path.exists("sounds"):
        os.makedirs("sounds")
    
    print("🎵 Generating professional ping pong sound effects...")
    
    sample_rate = 22050
    
    # Generate all sound files
    sounds_to_generate = [
        ("sounds/paddle_hit.wav", 0.08, generate_paddle_hit, "🏓 Paddle Hit"),
        ("sounds/wall_bounce.wav", 0.06, generate_wall_bounce, "💥 Wall Bounce"),
        ("sounds/score.wav", 0.4, generate_score_sound, "🎯 Score Point"),
        ("sounds/game_win.wav", 0.8, generate_victory_sound, "🏆 Victory Fanfare")
    ]
    
    for filename, duration, generator, description in sounds_to_generate:
        print(f"Generating {description}...")
        frames = int(duration * sample_rate)
        audio_data = generator(frames, sample_rate, duration)
        save_wave_file(filename, audio_data, sample_rate)
        print(f"✅ Created {filename}")
    
    print("\n🎉 All sound effects generated successfully!")
    print("📁 Files saved in sounds/ directory:")
    for filename, _, _, description in sounds_to_generate:
        file_size = os.path.getsize(filename) if os.path.exists(filename) else 0
        print(f"   • {filename} - {description} ({file_size} bytes)")
    
    print("\n🎮 Your Ping Pong game now has professional audio effects!")
    print("🔊 Run python main.py to experience the enhanced gameplay!")