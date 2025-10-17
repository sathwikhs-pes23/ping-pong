#!/usr/bin/env python3
"""
Game Test Suite

Quick validation script to verify all game features work correctly.
Run this before committing changes or deploying.
"""

import os
import sys

def test_imports():
    """Test that all required modules can be imported"""
    print("🧪 Testing imports...")
    try:
        import pygame
        import numpy as np
        from game.game_engine import GameEngine
        from game.paddle import Paddle
        from game.ball import Ball
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_sound_files():
    """Test that all sound files exist"""
    print("🔊 Testing sound files...")
    required_sounds = [
        'sounds/paddle_hit.wav',
        'sounds/wall_bounce.wav', 
        'sounds/score.wav',
        'sounds/game_win.wav'
    ]
    
    missing = []
    for sound_file in required_sounds:
        if not os.path.exists(sound_file):
            missing.append(sound_file)
    
    if missing:
        print(f"❌ Missing sound files: {missing}")
        return False
    else:
        print("✅ All sound files present")
        return True

def test_game_creation():
    """Test that game engine can be created without errors"""
    print("🎮 Testing game engine creation...")
    try:
        import pygame
        from game.game_engine import GameEngine
        
        pygame.init()
        pygame.mixer.init()
        
        engine = GameEngine(800, 600)
        print("✅ Game engine created successfully")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"❌ Game engine creation failed: {e}")
        return False

def test_file_structure():
    """Test that required files and directories exist"""
    print("📁 Testing file structure...")
    required_files = [
        'main.py',
        'README.md', 
        'requirements.txt',
        'sound_guide.md',
        'game/__init__.py',
        'game/game_engine.py',
        'game/paddle.py',
        'game/ball.py'
    ]
    
    required_dirs = [
        'game/',
        'sounds/'
    ]
    
    missing = []
    
    # Check files
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing.append(file_path)
    
    # Check directories  
    for dir_path in required_dirs:
        if not os.path.isdir(dir_path):
            missing.append(dir_path)
    
    if missing:
        print(f"❌ Missing files/directories: {missing}")
        return False
    else:
        print("✅ File structure complete")
        return True

def main():
    """Run all tests"""
    print("🚀 Starting Ping Pong Game Test Suite\n")
    
    tests = [
        test_file_structure,
        test_imports,
        test_sound_files,
        test_game_creation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Game is ready for deployment.")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix issues before deploying.")
        return 1

if __name__ == "__main__":
    sys.exit(main())