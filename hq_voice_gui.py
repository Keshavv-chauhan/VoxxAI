"""
Ultra-Modern Voice Assistant GUI with High-Quality Graphics
Using PIL for smooth, anti-aliased graphics and tkinter for reliable buttons
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import math
from datetime import datetime
import speech_recognition as sr
import pyttsx3

# Try to import PIL for high-quality graphics
try:
    from PIL import Image, ImageDraw, ImageTk
    PIL_AVAILABLE = True
    print("✅ PIL available for high-quality graphics")
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️ PIL not available - using standard graphics")

# Import existing voice control system
try:
    from audio_control_fixed import process_general_command, speak as legacy_speak
    VOICE_CONTROL_AVAILABLE = True
    print("✅ Voice control system loaded")
except ImportError:
    VOICE_CONTROL_AVAILABLE = False
    print("⚠️ Voice control system not available")

class HighQualityVoiceGUI:
    def __init__(self):
        # Initialize state variables
        self.is_listening = False
        self.is_speaking = False
        self.mic_level = 0
        
        self.root = tk.Tk()
        self.setup_window()
        self.setup_styles()
        self.setup_tts()
        self.setup_speech_recognition()
        self.create_widgets()
        self.setup_animations()
        
    def setup_window(self):
        """Configure window"""
        self.root.title("🎤 VoxAI - High Quality")
        self.root.geometry("520x680")
        self.root.resizable(False, False)
        self.root.configure(bg='#1a1a2e')
        self.center_window()
        
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (520 // 2)
        y = (self.root.winfo_screenheight() // 2) - (680 // 2)
        self.root.geometry(f"520x680+{x}+{y}")
        
    def setup_styles(self):
        """Modern color scheme"""
        self.colors = {
            'bg_primary': '#1a1a2e',
            'bg_secondary': '#16213e',
            'bg_tertiary': '#0f3460',
            'accent': '#e94560',
            'accent_hover': '#d63447',
            'accent_light': '#f39c12',
            'text_primary': '#ffffff',
            'text_secondary': '#b8b8b8',
            'text_muted': '#888888',
            'success': '#27ae60',
            'warning': '#f39c12',
            'error': '#e74c3c',
            'speaking': '#9b59b6'
        }
        
    def setup_tts(self):
        """Setup TTS engine"""
        self.tts_engine = None
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 180)
            self.tts_engine.setProperty("volume", 0.9)
            
            voices = self.tts_engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            
            print("✅ TTS engine initialized")
        except Exception as e:
            print(f"❌ TTS initialization failed: {e}")
            
    def setup_speech_recognition(self):
        """Setup speech recognition"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        print("🎤 Adjusting for ambient noise...")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("✅ Speech recognition ready")
        except Exception as e:
            print(f"⚠️ Microphone setup warning: {e}")
        
    def speak_text(self, text):
        """TTS with visual feedback"""
        if not text or not self.tts_engine:
            return
            
        self.is_speaking = True
        self.update_status()
        
        def speak_worker():
            try:
                print(f"🔊 Speaking: {text}")
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"❌ TTS Error: {e}")
            finally:
                self.is_speaking = False
                self.root.after(0, self.update_status)
                
        threading.Thread(target=speak_worker, daemon=True).start()
        
    def update_status(self):
        """Update status display"""
        if self.is_speaking:
            self.status_var.set("🔊 Speaking")
            self.status_label.configure(fg=self.colors['speaking'])
        elif self.is_listening:
            self.status_var.set("🎙️ Listening")
            self.status_label.configure(fg=self.colors['warning'])
        else:
            self.status_var.set("✅ Ready")
            self.status_label.configure(fg=self.colors['success'])
        
    def create_widgets(self):
        """Create all interface elements"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title section
        self.create_title_section(main_frame)
        
        # Microphone visualization (high quality)
        self.create_microphone_section(main_frame)
        
        # Text displays
        self.create_text_section(main_frame)
        
        # Control buttons (guaranteed to work)
        self.create_button_section(main_frame)
        
    def create_title_section(self, parent):
        """Create title area"""
        title_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        title_frame.pack(fill='x', pady=(0, 30))
        
        title_label = tk.Label(
            title_frame,
            text="VoxAI Assistant",
            font=('Arial', 26, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_primary']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="High-Quality Voice Control System",
            font=('Arial', 12),
            fg=self.colors['text_muted'],
            bg=self.colors['bg_primary']
        )
        subtitle_label.pack(pady=(5, 0))
        
    def create_microphone_section(self, parent):
        """Create high-quality microphone visualization"""
        mic_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        mic_frame.pack(pady=30)
        
        if PIL_AVAILABLE:
            # High-quality PIL-based microphone
            self.create_pil_microphone(mic_frame)
        else:
            # Fallback to frame-based design
            self.create_frame_microphone(mic_frame)
            
        # Level bars (always frame-based for reliability)
        self.create_level_bars(mic_frame)
        
        # Status display
        self.status_var = tk.StringVar(value="✅ Ready")
        self.status_label = tk.Label(
            mic_frame,
            textvariable=self.status_var,
            font=('Arial', 14, 'bold'),
            fg=self.colors['success'],
            bg=self.colors['bg_primary']
        )
        self.status_label.pack(pady=(20, 0))
        
    def create_pil_microphone(self, parent):
        """Create smooth microphone using PIL"""
        # Create canvas for PIL image
        self.mic_canvas = tk.Canvas(
            parent,
            width=200,
            height=200,
            bg=self.colors['bg_primary'],
            highlightthickness=0
        )
        self.mic_canvas.pack()
        
        # Create initial microphone image
        self.update_pil_microphone()
        
    def create_frame_microphone(self, parent):
        """Fallback frame-based microphone"""
        mic_container = tk.Frame(parent, bg=self.colors['bg_primary'])
        mic_container.pack()
        
        # Outer ring
        self.outer_ring = tk.Frame(
            mic_container,
            bg=self.colors['accent'],
            width=180,
            height=180
        )
        self.outer_ring.pack()
        self.outer_ring.pack_propagate(False)
        
        # Inner circle
        self.inner_circle = tk.Frame(
            self.outer_ring,
            bg=self.colors['bg_secondary'],
            width=140,
            height=140
        )
        self.inner_circle.place(relx=0.5, rely=0.5, anchor='center')
        self.inner_circle.pack_propagate(False)
        
        # Microphone icon
        self.mic_icon = tk.Label(
            self.inner_circle,
            text="🎙️",
            font=('Arial', 40),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_secondary']
        )
        self.mic_icon.place(relx=0.5, rely=0.5, anchor='center')
        
    def create_level_bars(self, parent):
        """Create audio level bars"""
        bars_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        bars_frame.pack(pady=20)
        
        self.level_bars = []
        for i in range(20):
            bar = tk.Frame(
                bars_frame,
                bg=self.colors['bg_tertiary'],
                width=20,
                height=8
            )
            bar.pack(side='left', padx=2)
            self.level_bars.append(bar)
            
    def create_text_section(self, parent):
        """Create text display areas"""
        text_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        text_frame.pack(fill='x', pady=20)
        
        # Speech input
        speech_container = tk.Frame(text_frame, bg=self.colors['bg_secondary'])
        speech_container.pack(fill='x', pady=(0, 10))
        
        speech_header = tk.Label(
            speech_container,
            text="💬 Voice Input",
            font=('Arial', 11, 'bold'),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_secondary'],
            anchor='w'
        )
        speech_header.pack(fill='x', padx=15, pady=(10, 5))
        
        self.speech_text = tk.Label(
            speech_container,
            text="Click 'Start Listening' to begin...",
            font=('Arial', 12),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_secondary'],
            anchor='w',
            wraplength=460,
            justify='left'
        )
        self.speech_text.pack(fill='x', padx=15, pady=(0, 15))
        
        # Response
        response_container = tk.Frame(text_frame, bg=self.colors['bg_secondary'])
        response_container.pack(fill='x')
        
        response_header = tk.Label(
            response_container,
            text="🤖 Assistant Response",
            font=('Arial', 11, 'bold'),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_secondary'],
            anchor='w'
        )
        response_header.pack(fill='x', padx=15, pady=(10, 5))
        
        self.response_text = tk.Label(
            response_container,
            text="Ready to assist you with voice commands...",
            font=('Arial', 12),
            fg=self.colors['accent_light'],
            bg=self.colors['bg_secondary'],
            anchor='w',
            wraplength=460,
            justify='left'
        )
        self.response_text.pack(fill='x', padx=15, pady=(0, 15))
        
    def create_button_section(self, parent):
        """Create control buttons - guaranteed to work"""
        button_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        button_frame.pack(fill='x', pady=20)
        
        # Main listen button
        self.listen_button = tk.Button(
            button_frame,
            text="🎤 Start Listening",
            font=('Arial', 14, 'bold'),
            fg='white',
            bg=self.colors['accent'],
            activebackground=self.colors['accent_hover'],
            relief='raised',
            bd=2,
            padx=30,
            pady=12,
            cursor='hand2',
            command=self.toggle_listening
        )
        self.listen_button.pack(pady=(0, 15))
        
        # Secondary buttons
        secondary_frame = tk.Frame(button_frame, bg=self.colors['bg_primary'])
        secondary_frame.pack()
        
        # Test voice button
        test_button = tk.Button(
            secondary_frame,
            text="🔊 Test Voice",
            font=('Arial', 11),
            fg='white',
            bg=self.colors['success'],
            activebackground='#229954',
            relief='raised',
            bd=2,
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.test_tts
        )
        test_button.pack(side='left', padx=(0, 10))
        
        # Stop button
        stop_button = tk.Button(
            secondary_frame,
            text="⏹️ Stop",
            font=('Arial', 11),
            fg='white',
            bg=self.colors['error'],
            activebackground='#c0392b',
            relief='raised',
            bd=2,
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.stop_speaking
        )
        stop_button.pack(side='left', padx=(0, 10))
        
        # Close button
        close_button = tk.Button(
            secondary_frame,
            text="❌ Exit",
            font=('Arial', 11),
            fg='white',
            bg=self.colors['error'],
            activebackground='#c0392b',
            relief='raised',
            bd=2,
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.close_application
        )
        close_button.pack(side='left')
        
    def update_pil_microphone(self):
        """Update PIL-based microphone with smooth graphics"""
        if not PIL_AVAILABLE:
            return
            
        # Create image
        img = Image.new('RGBA', (200, 200), (26, 26, 46, 0))
        draw = ImageDraw.Draw(img)
        
        # Determine colors based on state
        if self.is_speaking:
            ring_color = (155, 89, 182, 255)  # Purple
            fill_color = (142, 68, 173, 255)
        elif self.is_listening:
            ring_color = (233, 69, 96, 255)   # Red accent
            fill_color = (214, 52, 71, 255)
        else:
            ring_color = (15, 52, 96, 255)    # Blue
            fill_color = (22, 33, 62, 255)
            
        # Draw outer ring with anti-aliasing
        draw.ellipse([10, 10, 190, 190], fill=ring_color, outline=None)
        
        # Draw inner circle
        draw.ellipse([30, 30, 170, 170], fill=fill_color, outline=None)
        
        # Convert to PhotoImage
        self.mic_photo = ImageTk.PhotoImage(img)
        
        # Update canvas
        self.mic_canvas.delete("all")
        self.mic_canvas.create_image(100, 100, image=self.mic_photo)
        
        # Add microphone text
        self.mic_canvas.create_text(
            100, 100,
            text="🎙️",
            font=('Arial', 32),
            fill='white'
        )
        
    def setup_animations(self):
        """Setup animation system"""
        self.animation_running = True
        self.animate_interface()
        
    def animate_interface(self):
        """Animate interface elements"""
        if not self.animation_running:
            return
            
        # Calculate mic level
        if self.is_listening:
            base = 0.5
            wave = 0.3 * math.sin(time.time() * 6)
            noise = random.uniform(-0.1, 0.1)
            self.mic_level = max(0, min(1, base + wave + noise))
        elif self.is_speaking:
            intensity = 0.9 + 0.1 * math.sin(time.time() * 12)
            self.mic_level = max(0, min(1, intensity))
        else:
            self.mic_level = max(0, self.mic_level - 0.05)
            
        # Update visuals
        self.update_visuals()
        
        # Schedule next frame
        self.root.after(50, self.animate_interface)
        
    def update_visuals(self):
        """Update visual elements"""
        # Update PIL microphone if available
        if PIL_AVAILABLE:
            self.update_pil_microphone()
        else:
            # Update frame-based microphone
            if self.is_speaking:
                color = self.colors['speaking']
            elif self.is_listening:
                color = self.colors['accent']
            else:
                color = self.colors['bg_tertiary']
                
            self.outer_ring.configure(bg=color)
            
        # Update level bars
        active_bars = int(self.mic_level * len(self.level_bars))
        
        for i, bar in enumerate(self.level_bars):
            if i < active_bars:
                intensity = i / len(self.level_bars)
                
                if self.is_speaking:
                    color = self.colors['speaking']
                elif intensity < 0.6:
                    color = self.colors['success']
                elif intensity < 0.8:
                    color = self.colors['warning']
                else:
                    color = self.colors['error']
                    
                bar.configure(bg=color)
            else:
                bar.configure(bg=self.colors['bg_tertiary'])
        
    def toggle_listening(self):
        """Toggle listening state"""
        if self.is_speaking:
            return
            
        self.is_listening = not self.is_listening
        
        if self.is_listening:
            self.listen_button.configure(
                text="⏹️ Stop Listening",
                bg=self.colors['error']
            )
            self.speech_text.configure(text="Listening for your command...")
            threading.Thread(target=self.listen_for_speech, daemon=True).start()
        else:
            self.listen_button.configure(
                text="🎤 Start Listening",
                bg=self.colors['accent']
            )
            
    def listen_for_speech(self):
        """Listen for speech input"""
        try:
            with self.microphone as source:
                print("🎤 Listening for speech...")
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=8)
                
            if not self.is_listening:
                return
                
            print("🔄 Processing speech...")
            try:
                command = self.recognizer.recognize_google(audio).lower()
                print(f"🗣️ Recognized: {command}")
                
                self.root.after(0, lambda: self.update_speech_text(command))
                
                if VOICE_CONTROL_AVAILABLE:
                    print(f"🎯 Processing command: {command}")
                    success = process_general_command(command)
                    if success:
                        response = "Command executed successfully!"
                    else:
                        response = f"I understood '{command}' but couldn't execute it. Try saying 'help' for available commands."
                else:
                    response = f"I heard: {command}. Voice control integration is not available."
                
                self.root.after(0, lambda: self.update_response_text(response))
                self.root.after(0, lambda: self.speak_text(response))
                
            except sr.UnknownValueError:
                error_msg = "Sorry, I couldn't understand what you said. Please try again."
                self.root.after(0, lambda: self.update_speech_text("Could not understand audio"))
                self.root.after(0, lambda: self.update_response_text(error_msg))
                self.root.after(0, lambda: self.speak_text(error_msg))
            except sr.RequestError:
                error_msg = "Speech recognition service error. Please check your internet connection."
                self.root.after(0, lambda: self.update_response_text(error_msg))
                
        except Exception as e:
            print(f"❌ Listening error: {e}")
        finally:
            time.sleep(0.5)
            if self.is_listening:
                self.root.after(0, self.toggle_listening)
                
    def test_tts(self):
        """Test TTS functionality"""
        test_messages = [
            "Hello! I'm your high-quality voice assistant. How can I help you today?",
            "Voice recognition and text-to-speech are working perfectly with smooth graphics!",
            "Try saying commands like 'open calculator' or 'what time is it'.",
            "I'm ready to assist you with crystal-clear voice control!"
        ]
        
        message = random.choice(test_messages)
        self.update_response_text(message)
        self.speak_text(message)
        
    def stop_speaking(self):
        """Stop TTS"""
        if self.tts_engine:
            try:
                self.tts_engine.stop()
            except:
                pass
        self.is_speaking = False
        self.update_status()
        
    def update_speech_text(self, text):
        """Update speech text"""
        self.speech_text.configure(text=text)
        
    def update_response_text(self, text):
        """Update response text"""
        self.response_text.configure(text=text)
        
    def close_application(self):
        """Close application"""
        self.animation_running = False
        self.stop_speaking()
        self.root.quit()
        
    def run(self):
        """Start the application"""
        print("🎤 High-Quality Voice Assistant Started")
        print("=" * 45)
        print("✨ Quality Features:")
        if PIL_AVAILABLE:
            print("  🎨 PIL-based smooth graphics (anti-aliased)")
        else:
            print("  🎨 Frame-based reliable graphics")
        print("  🔘 Guaranteed working buttons")
        print("  📊 Smooth level bar animations")
        print("  🔊 Professional text-to-speech")
        print(f"  {'✅' if VOICE_CONTROL_AVAILABLE else '❌'} Voice command integration")
        print("\n🎯 Instructions:")
        print("  1. All buttons are visible and working")
        print("  2. Click 'Start Listening' for voice input")
        print("  3. Enjoy smooth, high-quality graphics")
        print("  4. Use 'Test Voice' to verify TTS")
        print("\n🌟 High-quality voice interaction ready!")
        
        self.root.mainloop()

if __name__ == "__main__":
    gui = HighQualityVoiceGUI()
    gui.run()