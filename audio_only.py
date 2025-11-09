"""
Audio-only control system.
Voice commands for volume and system control without face detection.
"""

import audio_control as ac
import time

def main():
    """Main audio control application"""
    try:
        print("🔊 Audio Control System")
        print("=" * 40)
        
        # Initialize speech engine
        ac.init_speech_engine()
        ac.speak("Audio control system ready")
        
        print("\nAvailable voice commands:")
        print("📢 Volume Commands:")
        print("   - 'volume up' / 'volume down'")
        print("   - 'volume max' / 'volume min'") 
        print("   - 'set volume [number]' (e.g. 'set volume 50')")
        print("   - 'mute' / 'unmute'")
        print("\n🎤 System Commands:")
        print("   - 'exit' / 'quit' - Close the application")
        
        print("\n🎙️ Listening for voice commands...")
        print("Speak clearly into your microphone")
        print("Press Ctrl+C to force quit\n")
        
        # Main voice command loop
        while True:
            try:
                command = ac.listen_command()
                if not command:
                    continue
                    
                print(f"🗣️ Command received: '{command}'")
                
                # Handle exit commands
                if "exit" in command or "quit" in command or "stop" in command:
                    ac.speak("Goodbye!")
                    print("👋 Shutting down...")
                    break
                
                # Handle volume commands
                if any(word in command for word in ["volume", "mute", "unmute"]):
                    ac.change_volume(command)
                else:
                    # Unknown command
                    print(f"❓ Unknown command: {command}")
                    ac.speak("Sorry, I didn't understand that command")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Ctrl+C pressed - shutting down...")
                ac.speak("System shutting down")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                continue
                
    except Exception as e:
        print(f"❌ Fatal error: {e}")
    finally:
        print("🔊 Audio control system stopped")

if __name__ == "__main__":
    main()