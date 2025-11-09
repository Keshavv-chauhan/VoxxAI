#!/usr/bin/env python3
"""
Enhanced Voice Recognition GUI with Text-to-Speech Integration
Beautiful interface with mic levels, response display, and voice feedback
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import math
from datetime import datetime
import speech_recognition as sr

# TTS imports
import pyttsx3
try:
    import torch
    import scipy.io.wavfile
    from transformers import AutoTokenizer, VitsModel
    TRANSFORMER_TTS_AVAILABLE = True
except ImportError:
    TRANSFORMER_TTS_AVAILABLE = False
    print("⚠️ Transformer TTS not available - using pyttsx3 only")

# Import existing voice control system
try:
    from audio_control_fixed import process_general_command, speak as legacy_speak
    VOICE_CONTROL_AVAILABLE = True
except ImportError:
    VOICE_CONTROL_AVAILABLE = False
    print("⚠️ Voice control system not available")

class EnhancedVoiceGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        self.setup_styles()
        self.create_widgets()
        self.setup_animations()
        self.setup_tts()
        self.setup_speech_recognition()
        
        # State variables
        self.is_listening = False
        self.is_speaking = False
        self.mic_level = 0
        self.current_text = ""
        self.response_text = ""
        
    def setup_window(self):
        """Configure the main window"""
        self.root.title("🎤 Enhanced Voice Assistant")
        self.root.geometry("450x350")
        self.root.resizable(False, False)
        
        # Modern window styling
        self.root.configure(bg='#1e1e1e')
        
        # Make window stay on top
        self.root.attributes('-topmost', True)
        
        # Center the window
        self.center_window()
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.root.winfo_screenheight() // 2) - (350 // 2)
        self.root.geometry(f"450x350+{x}+{y}")
        
    def setup_styles(self):
        """Configure modern styling"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Modern color scheme
        self.colors = {
            'bg_primary': '#1e1e1e',
            'bg_secondary': '#2d2d2d', 
            'accent': '#0078d4',
            'accent_hover': '#106ebe',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'success': '#107c10',
            'warning': '#ff8c00',
            'error': '#d13438',
            'speaking': '#8b5cf6'
        }
        
    def setup_tts(self):
        """Setup text-to-speech engines"""
        # Initialize pyttsx3 engine
        self.tts_engine = None
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 180)
            self.tts_engine.setProperty("volume", 0.9)
            print("✅ pyttsx3 TTS engine initialized")
        except Exception as e:
            print(f"❌ pyttsx3 TTS initialization failed: {e}")
            
        # Initialize transformer TTS if available
        self.transformer_tts = None
        if TRANSFORMER_TTS_AVAILABLE:
            try:
                device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                self.transformer_model = VitsModel.from_pretrained("facebook/mms-tts-hin").to(device)
                self.transformer_tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-hin")
                self.transformer_tts = True
                print("✅ Transformer TTS model loaded")
            except Exception as e:
                print(f"❌ Transformer TTS initialization failed: {e}")
                self.transformer_tts = False
        
    def setup_speech_recognition(self):
        """Setup speech recognition"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        print("🎤 Adjusting for ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("✅ Speech recognition ready")
        
    def speak_text(self, text, use_transformer=False):
        """Convert text to speech with visual feedback"""
        if not text:
            return
            
        self.is_speaking = True
        self.update_speaking_status(True)
        
        def speak_worker():
            try:
                if use_transformer and self.transformer_tts:
                    # Use transformer TTS
                    self.speak_with_transformer(text)
                elif self.tts_engine:
                    # Use pyttsx3
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                else:
                    print(f"🔊 Would speak: {text}")
                    time.sleep(len(text) * 0.05)  # Simulate speaking time
                    
            except Exception as e:
                print(f"❌ TTS Error: {e}")
            finally:
                self.is_speaking = False
                self.root.after(0, lambda: self.update_speaking_status(False))
                
        # Run TTS in separate thread to avoid blocking GUI
        threading.Thread(target=speak_worker, daemon=True).start()
        
    def speak_with_transformer(self, text):
        """Use transformer-based TTS"""
        try:
            inputs = self.transformer_tokenizer(text, return_tensors="pt")
            with torch.no_grad():
                output = self.transformer_model(**inputs).waveform
            
            # Save and play audio (simplified for demo)
            output_path = "temp_tts_output.wav"
            scipy.io.wavfile.write(
                output_path,
                rate=self.transformer_model.config.sampling_rate,
                data=output.float().numpy().T,
            )
            
            # Play audio file (you might need to implement audio playback)
            print(f"🔊 Generated TTS audio: {output_path}")
            
        except Exception as e:
            print(f"❌ Transformer TTS error: {e}")
            # Fallback to pyttsx3
            if self.tts_engine:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
        
    def update_speaking_status(self, is_speaking):
        """Update visual indicators when speaking"""
        if is_speaking:
            self.status_label.configure(
                text="🔊 Speaking",
                fg=self.colors['speaking']
            )
            self.mic_icon.configure(text="🔊")
        else:
            if self.is_listening:
                self.status_label.configure(
                    text="● Listening",
                    fg=self.colors['warning']
                )
                self.mic_icon.configure(text="🎙️")
            else:
                self.status_label.configure(
                    text="● Ready",
                    fg=self.colors['success']
                )
                self.mic_icon.configure(text="🎙️")
        
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header with title and status
        self.create_header()
        
        # Microphone visualization
        self.create_mic_visualization()
        
        # Text display areas
        self.create_text_displays()
        
        # Control buttons
        self.create_controls()
        
        # TTS controls
        self.create_tts_controls()
        
    def create_header(self):
        """Create header with title and status"""
        header_frame = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 10))
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="🎤 Enhanced Voice Assistant",
            font=('Segoe UI', 14, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_primary']
        )
        title_label.pack(side='left')
        
        # Status indicator
        self.status_label = tk.Label(
            header_frame,
            text="● Ready",
            font=('Segoe UI', 10),
            fg=self.colors['success'],
            bg=self.colors['bg_primary']
        )
        self.status_label.pack(side='right')
        
    def create_mic_visualization(self):
        """Create microphone level visualization"""
        mic_frame = tk.Frame(self.main_frame, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        mic_frame.pack(fill='x', pady=(0, 10))
        
        # Mic icon and levels container
        viz_container = tk.Frame(mic_frame, bg=self.colors['bg_secondary'])
        viz_container.pack(fill='x', padx=15, pady=10)
        
        # Microphone icon
        self.mic_icon = tk.Label(
            viz_container,
            text="🎙️",
            font=('Segoe UI', 24),
            bg=self.colors['bg_secondary']
        )
        self.mic_icon.pack(side='left', padx=(0, 15))
        
        # Level bars container
        levels_frame = tk.Frame(viz_container, bg=self.colors['bg_secondary'])
        levels_frame.pack(side='left', fill='x', expand=True)
        
        # Create level bars
        self.level_bars = []
        bar_frame = tk.Frame(levels_frame, bg=self.colors['bg_secondary'])
        bar_frame.pack(fill='x', pady=5)
        
        for i in range(20):
            bar = tk.Frame(
                bar_frame,
                width=15,
                height=8,
                bg='#404040',
                relief='flat'
            )
            bar.pack(side='left', padx=1)
            self.level_bars.append(bar)
            
    def create_text_displays(self):
        """Create text display areas"""
        # Recognized speech display
        speech_frame = tk.Frame(self.main_frame, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        speech_frame.pack(fill='x', pady=(0, 5))
        
        speech_label = tk.Label(
            speech_frame,
            text="🗣️ Recognized:",
            font=('Segoe UI', 9, 'bold'),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_secondary'],
            anchor='w'
        )
        speech_label.pack(fill='x', padx=10, pady=(5, 0))
        
        self.speech_text = tk.Label(
            speech_frame,
            text="Waiting for voice input...",
            font=('Segoe UI', 11),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_secondary'],
            anchor='w',
            wraplength=410,
            justify='left'
        )
        self.speech_text.pack(fill='x', padx=10, pady=(0, 10))
        
        # Response display
        response_frame = tk.Frame(self.main_frame, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        response_frame.pack(fill='x', pady=(0, 10))
        
        response_label = tk.Label(
            response_frame,
            text="🔊 Response:",
            font=('Segoe UI', 9, 'bold'),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_secondary'],
            anchor='w'
        )
        response_label.pack(fill='x', padx=10, pady=(5, 0))
        
        self.response_text_widget = tk.Label(
            response_frame,
            text="Ready to assist you...",
            font=('Segoe UI', 11),
            fg=self.colors['accent'],
            bg=self.colors['bg_secondary'],
            anchor='w',
            wraplength=410,
            justify='left'
        )
        self.response_text_widget.pack(fill='x', padx=10, pady=(0, 10))
        
    def create_controls(self):
        """Create control buttons"""
        controls_frame = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        controls_frame.pack(fill='x', pady=(0, 5))
        
        # Listen button
        self.listen_button = tk.Button(
            controls_frame,
            text="🎤 Start Listening",
            font=('Segoe UI', 10, 'bold'),
            fg='white',
            bg=self.colors['accent'],
            activebackground=self.colors['accent_hover'],
            relief='flat',
            padx=20,
            pady=8,
            command=self.toggle_listening
        )
        self.listen_button.pack(side='left', padx=(0, 5))
        
        # Stop speaking button
        self.stop_button = tk.Button(
            controls_frame,
            text="🔇 Stop",
            font=('Segoe UI', 10),
            fg='white',
            bg=self.colors['error'],
            activebackground='#b91418',
            relief='flat',
            padx=15,
            pady=8,
            command=self.stop_speaking
        )
        self.stop_button.pack(side='left', padx=(0, 5))
        
        # Close button
        close_button = tk.Button(
            controls_frame,
            text="✕ Close",
            font=('Segoe UI', 10),
            fg='white',
            bg=self.colors['error'],
            activebackground='#b91418',
            relief='flat',
            padx=15,
            pady=8,
            command=self.close_application
        )
        close_button.pack(side='right')
        
    def create_tts_controls(self):
        """Create TTS-specific controls"""
        tts_frame = tk.Frame(self.main_frame, bg=self.colors['bg_primary'])
        tts_frame.pack(fill='x')
        
        # TTS mode selection
        tts_label = tk.Label(
            tts_frame,
            text="🔊 TTS Mode:",
            font=('Segoe UI', 9),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_primary']
        )
        tts_label.pack(side='left')
        
        self.tts_mode = tk.StringVar(value="pyttsx3")
        
        # pyttsx3 radio button
        pyttsx3_radio = tk.Radiobutton(
            tts_frame,
            text="Fast",
            variable=self.tts_mode,
            value="pyttsx3",
            font=('Segoe UI', 9),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_primary'],
            selectcolor=self.colors['bg_secondary']
        )
        pyttsx3_radio.pack(side='left', padx=(10, 5))
        
        if TRANSFORMER_TTS_AVAILABLE:
            # Transformer radio button
            transformer_radio = tk.Radiobutton(
                tts_frame,
                text="AI Voice",
                variable=self.tts_mode,
                value="transformer",
                font=('Segoe UI', 9),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_primary'],
                selectcolor=self.colors['bg_secondary']
            )
            transformer_radio.pack(side='left', padx=(0, 5))
        
    def setup_animations(self):
        """Setup animation timers"""
        self.animation_running = True
        self.animate_mic_levels()
        
    def animate_mic_levels(self):
        """Animate microphone level bars"""
        if not self.animation_running:
            return
            
        if self.is_listening:
            # Simulate mic levels with more realistic pattern
            base_level = 0.3
            variation = 0.4 * (1 + math.sin(time.time() * 3)) / 2
            noise = random.uniform(-0.1, 0.1)
            self.mic_level = max(0, min(1, base_level + variation + noise))
        elif self.is_speaking:
            # Show speaking levels
            speaking_level = 0.6 + 0.3 * math.sin(time.time() * 8)
            self.mic_level = max(0, min(1, speaking_level))
        else:
            # Fade out when not active
            self.mic_level = max(0, self.mic_level - 0.05)
            
        # Update visual bars
        self.update_level_bars()
        
        # Schedule next animation frame
        self.root.after(50, self.animate_mic_levels)
        
    def update_level_bars(self):
        """Update the visual level bars"""
        active_bars = int(self.mic_level * len(self.level_bars))
        
        for i, bar in enumerate(self.level_bars):
            if i < active_bars:
                # Color based on state and level intensity
                if self.is_speaking:
                    color = self.colors['speaking']  # Purple when speaking
                elif i < len(self.level_bars) * 0.6:
                    color = self.colors['success']  # Green for normal
                elif i < len(self.level_bars) * 0.8:
                    color = self.colors['warning']  # Orange for medium
                else:
                    color = self.colors['error']    # Red for high
                bar.configure(bg=color)
            else:
                bar.configure(bg='#404040')  # Inactive color
                
    def toggle_listening(self):
        """Toggle listening state"""
        if self.is_speaking:
            return  # Don't start listening while speaking
            
        self.is_listening = not self.is_listening
        
        if self.is_listening:
            self.listen_button.configure(
                text="🔴 Stop Listening",
                bg=self.colors['error']
            )
            self.status_label.configure(
                text="● Listening",
                fg=self.colors['warning']
            )
            self.speech_text.configure(text="Listening...")
            # Start actual listening in a separate thread
            threading.Thread(target=self.listen_for_speech, daemon=True).start()
        else:
            self.listen_button.configure(
                text="🎤 Start Listening",
                bg=self.colors['accent']
            )
            self.status_label.configure(
                text="● Ready",
                fg=self.colors['success']
            )
            
    def listen_for_speech(self):
        """Listen for actual speech input"""
        try:
            with self.microphone as source:
                # Listen for audio
                print("🎤 Listening for speech...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
            if not self.is_listening:
                return
                
            # Recognize speech
            print("🔄 Recognizing speech...")
            try:
                command = self.recognizer.recognize_google(audio).lower()
                print(f"🗣️ Recognized: {command}")
                
                # Update GUI with recognized text
                self.root.after(0, lambda: self.update_speech_text(command))
                
                # Process command and get response
                if VOICE_CONTROL_AVAILABLE:
                    success = process_general_command(command)
                    if success:
                        response = f"Command '{command}' executed successfully"
                    else:
                        response = f"Sorry, I couldn't execute '{command}'"
                else:
                    response = f"Heard: {command} (Voice control not available)"
                
                # Update GUI with response and speak it
                self.root.after(0, lambda: self.update_response_text(response))
                self.root.after(0, lambda: self.speak_response(response))
                
            except sr.UnknownValueError:
                error_msg = "Sorry, I didn't understand that"
                self.root.after(0, lambda: self.update_speech_text("Could not understand audio"))
                self.root.after(0, lambda: self.update_response_text(error_msg))
                self.root.after(0, lambda: self.speak_response(error_msg))
            except sr.RequestError as e:
                error_msg = f"Speech service error: {e}"
                self.root.after(0, lambda: self.update_response_text(error_msg))
                
        except Exception as e:
            print(f"❌ Listening error: {e}")
        finally:
            # Auto-stop listening
            time.sleep(1)
            if self.is_listening:
                self.root.after(0, self.toggle_listening)
                
    def speak_response(self, response):
        """Speak the response using selected TTS mode"""
        use_transformer = self.tts_mode.get() == "transformer"
        self.speak_text(response, use_transformer)
        
    def stop_speaking(self):
        """Stop current TTS"""
        if self.tts_engine:
            try:
                self.tts_engine.stop()
            except:
                pass
        self.is_speaking = False
        self.update_speaking_status(False)
        
    def update_speech_text(self, text):
        """Update recognized speech display"""
        self.speech_text.configure(text=text)
        
    def update_response_text(self, text):
        """Update response display"""
        self.response_text_widget.configure(text=text)
        
    def close_application(self):
        """Close the application"""
        self.animation_running = False
        self.stop_speaking()
        self.root.quit()
        
    def run(self):
        """Start the GUI application"""
        print("🎤 Enhanced Voice Assistant GUI Started")
        print("Features:")
        print("  ✅ Speech Recognition")
        print(f"  ✅ pyttsx3 TTS")
        print(f"  {'✅' if TRANSFORMER_TTS_AVAILABLE else '❌'} Transformer TTS")
        print(f"  {'✅' if VOICE_CONTROL_AVAILABLE else '❌'} Voice Control Integration")
        print("\n🎯 Click 'Start Listening' to begin!")
        
        self.root.mainloop()

if __name__ == "__main__":
    gui = EnhancedVoiceGUI()
    gui.run()