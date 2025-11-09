"""
Main application integrating face detection and audio control.
Handles missing dependencies gracefully.
"""

try:
    from face_auth import FaceAuth
    FACE_AUTH_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Face detection not available: {e}")
    FACE_AUTH_AVAILABLE = False

try:
    import audio_control_fixed as ac
    AUDIO_CONTROL_AVAILABLE = True
except ImportError as e:
    print(f"❌ Audio control not available: {e}")
    AUDIO_CONTROL_AVAILABLE = False

import threading
import time

def voice_control_thread(face_auth):
    """Handle voice commands in a separate thread"""
    if not AUDIO_CONTROL_AVAILABLE:
        print("❌ Audio control not available")
        return
    
    ac.speak("Enhanced voice control system activated")
    
    while True:
        command = ac.listen_command()
        if not command:
            continue
            
        if "exit" in command or "quit" in command:
            ac.speak("Shutting down")
            break
        elif "help" in command:
            ac.speak("I can open applications, create folders and files, search the web, control your system, check system information, and control volume")
        else:
            # Process any general command using the enhanced system
            processed = ac.process_general_command(command)
            if not processed:
                print(f"❓ Command not recognized: {command}")
                ac.speak("I didn't understand that. Say help for available commands")

def main():
    """Main application entry point"""
    try:
        print("🚀 HackCBS Audio Control System")
        print("=" * 40)
        
        # Check available features
        if not AUDIO_CONTROL_AVAILABLE:
            print("❌ Audio control not available!")
            print("📦 Install dependencies: pip install -r requirements_minimal.txt")
            return
        
        print("Initializing audio control system...")
        print("📝 Face detection is currently disabled")
        
        # Initialize face detection (but don't use it)
        if FACE_AUTH_AVAILABLE:
            face_auth = FaceAuth()
        else:
            face_auth = None
            print("⚠️ Face detection not available - continuing with audio only")
        
        # Start voice control in a separate thread
        if AUDIO_CONTROL_AVAILABLE:
            voice_thread = threading.Thread(target=voice_control_thread, args=(face_auth,))
            voice_thread.daemon = True
            voice_thread.start()
        
        print("\nEnhanced Voice Control System Active!")
        print("Available voice commands:")
        print("\n📱 Applications:")
        print("- 'open calculator/notepad/browser/vs code'")
        print("- 'launch file explorer/task manager'")
        print("\n📁 File Operations:")
        print("- 'create folder [name]'")
        print("- 'create file [name]'")
        print("\n🌐 Web & Search:")
        print("- 'search for [query]'")
        print("- 'google [something]'")
        print("\n🔧 System Control:")
        print("- 'shutdown/restart/sleep'")
        print("- 'lock screen'")
        print("\n📊 System Info:")
        print("- 'what time/date'")
        print("- 'battery/memory/cpu status'")
        print("\n🔊 Volume Control:")
        print("- 'volume up/down/max/min'")
        print("- 'mute/unmute'")
        print("- 'set volume [number]'")
        print("\n💬 Other:")
        print("- 'exit/quit' - Close the application")
        print("- 'help' - Show available commands")
        
        # Keep the program running for voice commands
        print("\n🎙️ Enhanced voice control is active!")
        print("💡 Say 'help' for full command list")
        print("🗣️ Try: 'open calculator', 'create folder test', 'what time', 'volume up'")
        print("Press Ctrl+C to force quit")
        
        try:
            # Keep the main thread alive to listen for voice commands
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down...")
        
        # Uncomment the line below to enable face detection
        # if FACE_AUTH_AVAILABLE and face_auth:
        #     face_auth.run_detection()
        
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Check if dependencies are installed: pip install -r requirements_minimal.txt")
    finally:
        # Cleanup (face_auth cleanup not needed when face detection disabled)
        print("Audio control system stopped")
        # if FACE_AUTH_AVAILABLE and face_auth:
        #     face_auth.cleanup()

if __name__ == "__main__":
    main()