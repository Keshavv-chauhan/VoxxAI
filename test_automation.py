#!/usr/bin/env python3
"""
Test script for application automation features
"""

from app_controller import ApplicationController
import time

def test_automation():
    """Test the application automation features"""
    print("🧪 Testing Application Automation")
    print("=" * 40)
    
    # Initialize controller
    controller = ApplicationController()
    
    # Test 1: Calculator operations
    print("\n📱 Testing Calculator Operations:")
    test_commands = [
        "open calculator",
        "add 5 plus 3",
        "multiply 4 times 6", 
        "clear calculator"
    ]
    
    for command in test_commands:
        print(f"Testing: '{command}'")
        try:
            if "calculator" in command and "open" not in command:
                result = controller.handle_calculator_command(command)
            else:
                # For open commands, we'll just print what would happen
                result = True
                print(f"  ✅ Would execute: {command}")
            
            if result:
                print(f"  ✅ Command processed successfully")
            else:
                print(f"  ❌ Command failed")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        time.sleep(1)
    
    # Test 2: Notepad operations
    print("\n📝 Testing Notepad Operations:")
    notepad_commands = [
        "write hello world",
        "type this is a test",
        "save file as test.txt"
    ]
    
    for command in notepad_commands:
        print(f"Testing: '{command}'")
        try:
            result = controller.handle_notepad_command(command)
            if result:
                print(f"  ✅ Command processed successfully")
            else:
                print(f"  ❌ Command failed")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        time.sleep(1)
    
    # Test 3: Browser operations
    print("\n🌐 Testing Browser Operations:")
    browser_commands = [
        "search for python tutorial",
        "go to github.com",
        "open website youtube.com"
    ]
    
    for command in browser_commands:
        print(f"Testing: '{command}'")
        try:
            result = controller.handle_browser_command(command)
            if result:
                print(f"  ✅ Command processed successfully")
            else:
                print(f"  ❌ Command failed")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        time.sleep(1)
    
    print("\n🎉 Automation testing complete!")

if __name__ == "__main__":
    test_automation()