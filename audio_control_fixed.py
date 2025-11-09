"""
Enhanced system control module with voice commands.
Handles volume control, system tasks, file operations, application launching, and automation.
"""

from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from ctypes import cast, POINTER
import speech_recognition as sr
import pyttsx3
import re
import time
import subprocess
import os
import webbrowser
import psutil

# Import application automation
try:
    from app_controller import ApplicationController
    app_controller = ApplicationController()
    APP_AUTOMATION_AVAILABLE = True
    print("✅ Application automation loaded")
except ImportError:
    print("⚠️ Application automation not available - install pyautogui pygetwindow")
    APP_AUTOMATION_AVAILABLE = False
    app_controller = None

# Initialize text-to-speech engine
engine = None

def init_speech_engine():
    """Initialize the text-to-speech engine"""
    global engine
    if engine is None:
        engine = pyttsx3.init()
        engine.setProperty("rate", 180)
        engine.setProperty("volume", 0.9)

def speak(text):
    """Convert text to speech"""
    global engine
    try:
        if engine is None:
            init_speech_engine()
        print(f"🔊 Assistant: {text}")
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"❌ Speech error: {e}")

def change_volume_simple(command):
    """Simple volume control using Windows commands"""
    try:
        if "up" in command:
            # Increase volume by 10%
            os.system("powershell -Command \"& {$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]175)}\"")
            speak("Volume increased")
        elif "down" in command:
            # Decrease volume by 10%
            os.system("powershell -Command \"& {$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]174)}\"")
            speak("Volume decreased")
        elif "mute" in command:
            # Mute
            os.system("powershell -Command \"& {$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]173)}\"")
            speak("Audio muted")
        elif "max" in command:
            # Set volume to max (send volume up multiple times)
            for _ in range(10):
                os.system("powershell -Command \"& {$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]175)}\"")
                time.sleep(0.1)
            speak("Volume set to maximum")
        elif "min" in command:
            # Set volume to min (send volume down multiple times)
            for _ in range(10):
                os.system("powershell -Command \"& {$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]174)}\"")
                time.sleep(0.1)
            speak("Volume set to minimum")
        else:
            speak("Say volume up, down, max, min, or mute")
    except Exception as e:
        print(f"❌ Volume control error: {e}")
        speak("Sorry, volume control failed")

def open_application(command):
    """Open applications based on voice command"""
    try:
        app_mappings = {
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe',
            'paint': 'mspaint.exe',
            'explorer': 'explorer.exe',
            'file explorer': 'explorer.exe',
            'browser': 'start chrome',
            'edge': 'start msedge',
            'chrome': 'start chrome',
            'firefox': 'start firefox',
            'vs code': 'code',
            'visual studio code': 'code',
            'word': 'start winword',
            'excel': 'start excel',
            'powerpoint': 'start powerpnt',
            'task manager': 'taskmgr.exe',
            'control panel': 'control.exe',
            'settings': 'start ms-settings:',
            'terminal': 'start wt',
            'command prompt': 'cmd.exe',
            'powershell': 'start powershell',
            'web browser': 'start chrome'
        }
        
        # Find matching application
        app_name = None
        for key, value in app_mappings.items():
            if key in command.lower():
                app_name = key
                app_command = value
                break
        
        if app_name:
            print(f"🚀 Opening {app_name}...")
            try:
                if app_command.startswith('start '):
                    # Use Windows start command
                    os.system(app_command)
                else:
                    # Direct executable
                    subprocess.Popen(app_command, shell=True)
                speak(f"Opening {app_name}")
                return True
            except Exception as e:
                print(f"❌ Failed to open {app_name}: {e}")
                speak(f"Sorry, couldn't open {app_name}")
                return False
        else:
            # Try generic approach
            command_words = command.lower().split()
            if "open" in command_words:
                idx = command_words.index("open") + 1
                if idx < len(command_words):
                    app_name = " ".join(command_words[idx:])
                    try:
                        os.system(f"start {app_name}")
                        speak(f"Trying to open {app_name}")
                        return True
                    except:
                        pass
            
            speak("Application not recognized. Try calculator, notepad, or browser")
            return False
            
    except Exception as e:
        print(f"❌ Error opening application: {e}")
        speak("Sorry, couldn't open that application")
        return False

def create_folder(command):
    """Create folders based on voice command"""
    try:
        # Extract folder name from command
        words = command.lower().split()
        
        # Find the folder name after "create folder" or "make folder"
        folder_name = None
        if "create folder" in command.lower():
            idx = words.index("folder") + 1
            if idx < len(words):
                folder_name = " ".join(words[idx:])
        elif "make folder" in command.lower():
            idx = words.index("folder") + 1
            if idx < len(words):
                folder_name = " ".join(words[idx:])
        elif "new folder" in command.lower():
            idx = words.index("folder") + 1
            if idx < len(words):
                folder_name = " ".join(words[idx:])
        
        if folder_name:
            # Clean folder name
            folder_name = folder_name.strip()
            if not folder_name:
                folder_name = "NewFolder"
            
            # Create folder on desktop
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
            folder_path = os.path.join(desktop_path, folder_name)
            
            if not os.path.exists(folder_path):
                os.makedirs(folder_path)
                speak(f"Created folder {folder_name} on desktop")
                print(f"✅ Created folder: {folder_path}")
                return True
            else:
                speak(f"Folder {folder_name} already exists")
                return False
        else:
            speak("Please specify a folder name")
            return False
            
    except Exception as e:
        print(f"❌ Error creating folder: {e}")
        speak("Sorry, couldn't create folder")
        return False

def create_file(command):
    """Create files based on voice command"""
    try:
        words = command.lower().split()
        
        # Extract file name and type
        file_name = None
        file_extension = ".txt"  # default
        
        if "create file" in command.lower():
            idx = words.index("file") + 1
            if idx < len(words):
                file_parts = " ".join(words[idx:]).strip()
                if file_parts:
                    if "." in file_parts:
                        file_name = file_parts
                    else:
                        file_name = file_parts + file_extension
        
        if not file_name:
            file_name = f"NewFile{file_extension}"
        
        # Create file on desktop
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        file_path = os.path.join(desktop_path, file_name)
        
        if not os.path.exists(file_path):
            with open(file_path, 'w') as f:
                f.write(f"# File created by voice command\n# Created on {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            speak(f"Created file {file_name} on desktop")
            print(f"✅ Created file: {file_path}")
            return True
        else:
            speak(f"File {file_name} already exists")
            return False
            
    except Exception as e:
        print(f"❌ Error creating file: {e}")
        speak("Sorry, couldn't create file")
        return False

def system_control(command):
    """Handle system control commands"""
    try:
        if "shutdown" in command or "shut down" in command:
            speak("Shutting down system in 10 seconds. Say cancel to stop.")
            time.sleep(2)  # Give time to cancel
            os.system("shutdown /s /t 10")
            return True
        elif "restart" in command or "reboot" in command:
            speak("Restarting system in 10 seconds")
            os.system("shutdown /r /t 10")
            return True
        elif "cancel shutdown" in command or "cancel" in command:
            os.system("shutdown /a")
            speak("Shutdown cancelled")
            return True
        elif "lock screen" in command or "lock computer" in command:
            os.system("rundll32.exe user32.dll,LockWorkStation")
            speak("Screen locked")
            return True
        elif "sleep" in command or "hibernate" in command:
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            speak("System going to sleep")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ System control error: {e}")
        speak("Sorry, couldn't execute system command")
        return False

def handle_app_specific_command(command):
    """Handle application-specific automation commands"""
    try:
        if not APP_AUTOMATION_AVAILABLE:
            return False
            
        # Check if it's an automation command
        automation_keywords = [
            "calculate", "add", "plus", "subtract", "minus", "multiply", "times", "divide", "divided", "equals", "clear calculator",
            "write", "type", "save file", "new file", "clear notepad", 
            "search for", "navigate to", "go to", "open website", "new tab", "close tab"
        ]
        
        if any(keyword in command.lower() for keyword in automation_keywords):
            return app_controller.handle_application_command(command)
            
        return False
        
    except Exception as e:
        print(f"❌ App automation error: {e}")
        speak("Sorry, couldn't execute app command")
        return False

def web_search(command):
    """Perform web searches"""
    try:
        # Extract search query
        query = None
        if "search for" in command.lower():
            query = command.lower().split("search for")[1].strip()
        elif "google" in command.lower() and "search" in command.lower():
            query = command.lower().replace("google", "").replace("search", "").strip()
        elif "look up" in command.lower():
            query = command.lower().split("look up")[1].strip()
        
        if query:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            speak(f"Searching for {query}")
            return True
        else:
            speak("What would you like me to search for?")
            return False
            
    except Exception as e:
        print(f"❌ Web search error: {e}")
        speak("Sorry, couldn't perform web search")
        return False

def get_system_info(command):
    """Get system information"""
    try:
        if "time" in command or "what time" in command:
            current_time = time.strftime("%I:%M %p")
            speak(f"The time is {current_time}")
        elif "date" in command or "what date" in command:
            current_date = time.strftime("%A, %B %d, %Y")
            speak(f"Today is {current_date}")
        elif "battery" in command:
            try:
                battery = psutil.sensors_battery()
                if battery:
                    percent = battery.percent
                    speak(f"Battery is at {percent}%")
                else:
                    speak("Battery information not available")
            except:
                speak("Cannot check battery status")
        elif "memory" in command or "ram" in command:
            memory = psutil.virtual_memory()
            percent_used = memory.percent
            speak(f"Memory usage is {percent_used}%")
        elif "cpu" in command or "processor" in command:
            cpu_percent = psutil.cpu_percent(interval=1)
            speak(f"CPU usage is {cpu_percent}%")
        else:
            speak("I can tell you the time, date, battery, memory, or CPU usage")
        return True
        
    except Exception as e:
        print(f"❌ System info error: {e}")
        speak("Sorry, couldn't get system information")
        return False

def process_general_command(command):
    """Process general voice commands beyond volume control"""
    print(f"🎯 Processing command: {command}")
    
    command_lower = command.lower()
    
    # Application launching
    if any(word in command_lower for word in ["open", "launch", "start", "run"]):
        return open_application(command)
    
    # Folder creation
    elif any(phrase in command_lower for phrase in ["create folder", "make folder", "new folder"]):
        return create_folder(command)
    
    # File creation
    elif any(phrase in command_lower for phrase in ["create file", "make file", "new file"]):
        return create_file(command)
    
    # Web search
    elif any(phrase in command_lower for phrase in ["search for", "google", "look up"]):
        return web_search(command)
    
    # System control
    elif any(word in command_lower for word in ["shutdown", "restart", "sleep", "lock", "hibernate"]):
        return system_control(command)
    
    # System information
    elif any(word in command_lower for word in ["time", "date", "battery", "memory", "cpu"]):
        return get_system_info(command)
    
    # Volume control (existing functionality)
    elif any(word in command_lower for word in ["volume", "mute", "unmute"]):
        change_volume(command)
        return True
    
    else:
        # Check for application-specific commands if automation is available
        if APP_AUTOMATION_AVAILABLE and handle_app_specific_command(command):
            return True
        
        # Unknown command
        speak("I didn't understand that command. Try saying open calculator, create folder, volume up, or ask for help")
        return False

def change_volume_advanced(command):
    """Advanced volume control using pycaw"""
    try:
        # Get the default audio device
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        
        # Get current volume
        current_volume = volume.GetMasterVolumeLevelScalar()

        if "up" in command:
            new_volume = min(current_volume + 0.1, 1.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            speak(f"Volume increased to {int(new_volume * 100)}%")
        elif "down" in command:
            new_volume = max(current_volume - 0.1, 0.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            speak(f"Volume decreased to {int(new_volume * 100)}%")
        elif "max" in command or "full" in command:
            volume.SetMasterVolumeLevelScalar(1.0, None)
            speak("Volume set to maximum")
        elif "min" in command:
            volume.SetMasterVolumeLevelScalar(0.1, None)
            speak("Volume set to minimum")
        elif "mute" in command:
            volume.SetMute(1, None)
            speak("Audio muted")
        elif "unmute" in command:
            volume.SetMute(0, None)
            speak("Audio unmuted")
        elif "set" in command:
            numbers = re.findall(r"\d+", command)
            if numbers:
                percentage = min(100, max(0, int(numbers[0])))
                new_volume = percentage / 100.0
                volume.SetMasterVolumeLevelScalar(new_volume, None)
                speak(f"Volume set to {percentage}%")
            else:
                speak("Please specify a volume percentage")
        else:
            current_percentage = int(current_volume * 100)
            speak(f"Current volume is {current_percentage}%")
            
    except Exception as e:
        print(f"❌ Advanced volume control failed: {e}")
        # Fall back to simple method
        change_volume_simple(command)

def change_volume(command):
    """Main volume control function with fallback"""
    print(f"🎵 Processing volume command: {command}")
    
    # Try advanced method first, fall back to simple if it fails
    try:
        change_volume_advanced(command)
    except Exception as e:
        print(f"⚠️ Advanced method failed, trying simple method: {e}")
        change_volume_simple(command)

def listen_command():
    """Listen for voice command using microphone"""
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("🎙️ Listening for command...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            r.dynamic_energy_threshold = True
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            
        try:
            command = r.recognize_google(audio).lower()
            print(f"🗣️ You said: {command}")
            return command
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            speak("Sorry, I didn't catch that")
        except sr.RequestError as e:
            print(f"❌ Could not request results; {e}")
            speak("Sorry, I'm having trouble with the speech service")
    except Exception as e:
        print(f"❌ Error listening: {e}")
        speak("Sorry, there was an error with the microphone")
    
    return ""

def test_volume_control():
    """Test volume control functions"""
    print("🔧 Testing volume control...")
    
    # Test different commands
    test_commands = ["volume up", "volume down", "volume max", "volume min", "mute"]
    
    for cmd in test_commands:
        print(f"\n🧪 Testing: {cmd}")
        change_volume(cmd)
        time.sleep(2)

if __name__ == "__main__":
    # Test the enhanced control system
    init_speech_engine()
    speak("Enhanced voice control system ready")
    
    print("\n🎤 Enhanced Voice Control System")
    print("=" * 40)
    print("Available commands:")
    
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
    
    print("\n💬 Other:")
    print("- 'exit/quit' - Close application")
    print("- 'help' - Show available commands")
    
    while True:
        command = listen_command()
        if not command:
            continue
            
        if "exit" in command or "quit" in command:
            speak("Goodbye!")
            break
        elif "help" in command:
            speak("I can open applications, create folders and files, search the web, control your system, check system information, and control volume")
        else:
            # Process the general command
            processed = process_general_command(command)
            if not processed:
                print(f"❓ Unknown command: {command}")
                print("💡 Say 'help' for available commands")