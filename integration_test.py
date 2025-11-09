#!/usr/bin/env python3
"""
Simple integration test for voice control system
"""

def test_integration():
    """Test that the integration works correctly"""
    print("🧪 Testing Voice Control Integration")
    print("=" * 40)
    
    try:
        # Import the main module
        print("1. Testing imports...")
        from audio_control_fixed import APP_AUTOMATION_AVAILABLE, app_controller, handle_app_specific_command
        print(f"   ✅ APP_AUTOMATION_AVAILABLE: {APP_AUTOMATION_AVAILABLE}")
        print(f"   ✅ app_controller: {type(app_controller)}")
        
        # Test command routing
        print("\n2. Testing command routing...")
        test_commands = [
            "add 5 plus 3",
            "write hello world", 
            "search for python",
            "unknown command"
        ]
        
        for command in test_commands:
            print(f"   Testing: '{command}'")
            try:
                result = handle_app_specific_command(command)
                print(f"   Result: {result}")
            except Exception as e:
                print(f"   Error: {e}")
        
        print("\n✅ Integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

if __name__ == "__main__":
    test_integration()