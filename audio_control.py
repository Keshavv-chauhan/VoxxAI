"""
Audio and camera control module for voice commands.
Handles volume control, camera switching, and text-to-speech functionality.
"""

from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from ctypes import cast, POINTER
import speech_recognition as sr
import pyttsx3
import cv2
import re
import time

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
        print(f" Assistant: {text}")
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f" Speech error: {e}")

def get_all_cameras():
    """Get a list of all available cameras"""
    camera_list = []
    index = 0
    while True:
        cap = cv2.VideoCapture(index)
        if not cap.read()[0]:
            break
        else:
            camera_list.append(index)
        cap.release()
        index += 1
    return camera_list

def handle_camera_volume(command):
    """Adjust camera microphone volume if available"""
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            speak("No camera microphone found")
            return
            
        # Get current camera properties
        current_volume = cap.get(cv2.CAP_PROP_GAIN)
        
        if "up" in command:
            new_volume = min(current_volume + 1, 10)
            cap.set(cv2.CAP_PROP_GAIN, new_volume)
            speak(f"Camera microphone volume increased to {int(new_volume * 10)}%")
        elif "down" in command:
            new_volume = max(current_volume - 1, 0)
            cap.set(cv2.CAP_PROP_GAIN, new_volume)
            speak(f"Camera microphone volume decreased to {int(new_volume * 10)}%")
        elif "mute" in command:
            cap.set(cv2.CAP_PROP_GAIN, 0)
            speak("Camera microphone muted")
        elif "unmute" in command:
            cap.set(cv2.CAP_PROP_GAIN, 5)  # Set to 50%
            speak("Camera microphone unmuted")
        elif "max" in command:
            cap.set(cv2.CAP_PROP_GAIN, 10)
            speak("Camera microphone set to maximum")
        else:
            volume_percent = int(current_volume * 10)
            speak(f"Camera microphone volume is at {volume_percent}%")
            
        cap.release()
    except Exception as e:
        print(f" Camera volume error: {e}")
        speak("Sorry, couldn't adjust camera microphone")

def change_camera(command):
    """Switch between available cameras"""
    try:
        cameras = get_all_cameras()
        if not cameras:
            speak("No cameras found")
            return False
            
        if "next" in command or "switch" in command:
            # Find next available camera
            current_index = 0  # Default to first camera
            next_index = (current_index + 1) % len(cameras)
            speak(f"Switching to camera {next_index + 1}")
            return next_index
        elif "back" in command or "previous" in command:
            # Find previous camera
            current_index = 0  # Default to first camera
            prev_index = (len(cameras) - 1) if current_index == 0 else (current_index - 1)
            speak(f"Switching to camera {prev_index + 1}")
            return prev_index
        else:
            # Try to get specific camera number
            numbers = re.findall(r"\d+", command)
            if numbers:
                camera_num = int(numbers[0]) - 1
                if camera_num in cameras:
                    speak(f"Switching to camera {camera_num + 1}")
                    return camera_num
                else:
                    speak(f"Camera {camera_num + 1} not found")
            else:
                speak("Available cameras: " + ", ".join([str(i+1) for i in cameras]))
        return False
    except Exception as e:
        print(f" Camera switch error: {e}")
        speak("Sorry, couldn't switch cameras")
        return False

def change_volume(command):
    """
    Change system volume based on voice command.
    Supports: volume up/down/max/min, mute/unmute, camera volume
    """
    try:
        # Check for camera-specific commands
        if "camera" in command:
            handle_camera_volume(command)
            return

        # System volume control
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        current_volume = volume.GetMasterVolumeLevelScalar()

        # Volume adjustments
        if "up" in command:
            new_volume = min(current_volume + 0.1, 1.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            speak(f"System volume increased to {int(new_volume * 100)}%")
        elif "down" in command:
            new_volume = max(current_volume - 0.1, 0.0)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            speak(f"System volume decreased to {int(new_volume * 100)}%")
        elif "max" in command or "full" in command:
            volume.SetMasterVolumeLevelScalar(1.0, None)
            speak("System volume set to maximum")
        elif "min" in command:
            volume.SetMasterVolumeLevelScalar(0.1, None)
            speak("System volume set to minimum")
        elif "mute" in command:
            volume.SetMute(1, None)
            speak("System audio muted")
        elif "unmute" in command:
            volume.SetMute(0, None)
            volume.SetMasterVolumeLevelScalar(current_volume, None)
            speak("System audio unmuted")
        elif "set" in command:
            try:
                numbers = re.findall(r"\d+", command)
                if numbers:
                    percentage = min(100, max(0, int(numbers[0])))
                    new_volume = percentage / 100.0
                    volume.SetMasterVolumeLevelScalar(new_volume, None)
                    speak(f"System volume set to {percentage}%")
                else:
                    speak("Please specify a volume percentage")
            except:
                speak("Sorry, I couldn't set that volume level")
        else:
            current_percentage = int(current_volume * 100)
            speak(f"System volume is {current_percentage}%")
    except Exception as e:
        print(f" Volume control error: {e}")
        speak("Sorry, I couldn't adjust the volume")

def listen_command():
    """Listen for voice command using microphone"""
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print(" Listening for command...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            r.dynamic_energy_threshold = True
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            
        try:
            command = r.recognize_google(audio).lower()
            print(f" You said: {command}")
            return command
        except sr.UnknownValueError:
            print(" Could not understand audio")
            speak("Sorry, I didn't catch that")
        except sr.RequestError as e:
            print(f" Could not request results; {e}")
            speak("Sorry, I'm having trouble with the speech service")
    except Exception as e:
        print(f" Error listening: {e}")
        speak("Sorry, there was an error with the microphone")
    
    return ""

if __name__ == "__main__":
    # Initialize and start control system
    speak("Audio and camera control system ready")
    print("\nAvailable commands:")
    print("1. Camera commands:")
    print("   - camera next/previous")
    print("   - switch to camera 1/2/3")
    print("   - camera volume up/down")
    print("   - camera mute/unmute")
    print("\n2. System volume commands:")
    print("   - volume up/down")
    print("   - volume max/min")
    print("   - set volume 50")
    print("   - mute/unmute")
    print("\n3. Other commands:")
    print("   - exit/quit")
    
    while True:
        cmd = listen_command()
        if "camera" in cmd:
            if "volume" in cmd or "mute" in cmd or "unmute" in cmd:
                handle_camera_volume(cmd)
            else:
                change_camera(cmd)
        elif "volume" in cmd or "mute" in cmd or "unmute" in cmd:
            change_volume(cmd)
        elif "exit" in cmd or "quit" in cmd:
            speak("Goodbye!")
            break