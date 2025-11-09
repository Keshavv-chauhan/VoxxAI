"""
Ultra-Modern Voice Recognition GUI with HD Graphics
Beautiful glassmorphic interface with advanced visualizations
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

# Import existing voice control system
try:
    from audio_control_fixed import process_general_command, speak as legacy_speak
    VOICE_CONTROL_AVAILABLE = True
    print("✅ Voice control system loaded")
except ImportError:
    VOICE_CONTROL_AVAILABLE = False
    print("⚠️ Voice control system not available")

# Import face recognition system
try:
    from face_auth import FaceAuth
    FACE_AUTH_AVAILABLE = True
    print("✅ Face authentication system loaded")
except ImportError:
    FACE_AUTH_AVAILABLE = False
    print("⚠️ Face authentication system not available")

class VoiceAssistantGUI:
    def __init__(self):
        self.is_listening = False
        self.is_speaking = False
        self.mic_level = 0
        self.particles = []
        
        # Initialize face authentication system
        self.face_auth = None
        self.face_authenticated = False
        if FACE_AUTH_AVAILABLE:
            try:
                self.face_auth = FaceAuth()
                print("✅ Face authentication initialized")
            except Exception as e:
                print(f"⚠️ Failed to initialize face authentication: {e}")
                self.face_auth = None
        
        self.root = tk.Tk()
        self.setup_window()
        self.setup_styles()
        self.setup_tts()
        self.setup_speech_recognition()
        self.create_widgets()
        self.setup_animations()
        
    def setup_window(self):
        """Configure main window with premium styling"""
        self.root.title("VoxAI Premium")
        self.root.geometry("600x750")
        self.root.resizable(False, False)
        
        # Dark premium background
        self.root.configure(bg='#0a0a0f')
        
        # Center window
        self.center_window()
        
        # Smooth window border
        self.root.configure(highlightbackground='#1a1a2e', highlightthickness=2)
        
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - 300
        y = (self.root.winfo_screenheight() // 2) - 375
        self.root.geometry(f"600x950+{x}+{y}")
        
    def setup_styles(self):
        """Premium color palette with modern gradients"""
        self.colors = {
            'bg_deep': '#0a0a0f',
            'bg_card': '#16161f',
            'bg_elevated': '#1f1f2e',
            'accent_primary': '#6366f1',
            'accent_glow': '#818cf8',
            'accent_bright': '#a5b4fc',
            'text_white': '#ffffff',
            'text_gray': '#9ca3af',
            'text_dim': '#6b7280',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'speaking': '#a78bfa',
            'glass': 'rgba(255,255,255,0.05)',
            'shadow': '#00000066'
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
        
    def speak_text(self, text, resume_listening=False):
        """TTS with visual feedback"""
        if not text or not self.tts_engine:
            return
            
        self.is_speaking = True
        self.update_speaking_status(True)
        
        def speak_worker():
            try:
                print(f"🔊 Speaking: {text}")
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                time.sleep(1.0)
                print("✅ TTS finished")
            except Exception as e:
                print(f"❌ TTS Error: {e}")
            finally:
                self.is_speaking = False
                self.root.after(0, lambda: self.update_speaking_status(False))
                
                if resume_listening:
                    print("🔄 Auto-resuming listening in 1 second...")
                    self.root.after(1000, self.start_listening_auto)  # 1 second delay
                
        threading.Thread(target=speak_worker, daemon=True).start()
        
    def update_speaking_status(self, is_speaking):
        """Update status indicators"""
        if is_speaking:
            self.status_label.configure(text="Speaking", fg=self.colors['speaking'])
        else:
            if self.is_listening:
                self.status_label.configure(text="Listening", fg=self.colors['warning'])
            else:
                self.status_label.configure(text="Ready", fg=self.colors['success'])
        
    def create_widgets(self):
        """Create premium UI widgets"""
        # Main container
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg_deep'])
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        self.create_premium_header()
        
        # Visualization centerpiece
        self.create_hd_visualization()
        
        # Text displays
        self.create_glass_text_displays()
        
        # Controls
        self.create_premium_controls()
        
        # Footer
        self.create_footer()
        
    def create_premium_header(self):
        """Premium header with glow effect"""
        header = tk.Frame(self.main_frame, bg=self.colors['bg_deep'])
        header.pack(fill='x', pady=(0, 20))
        
        # Logo/Brand with glow
        brand_frame = tk.Frame(header, bg=self.colors['bg_deep'])
        brand_frame.pack()
        
        title = tk.Label(
            brand_frame,
            text="V O X  A I",
            font=('Arial', 28, 'bold'),
            fg=self.colors['accent_bright'],
            bg=self.colors['bg_deep']
        )
        title.pack()
        
        subtitle = tk.Label(
            brand_frame,
            text="Premium Voice Assistant",
            font=('Arial', 11),
            fg=self.colors['text_gray'],
            bg=self.colors['bg_deep']
        )
        subtitle.pack(pady=(5, 0))
        
    def create_hd_visualization(self):
        """HD visualization with particles and glow"""
        viz_frame = tk.Frame(self.main_frame, bg=self.colors['bg_deep'])
        viz_frame.pack(pady=20)
        
        # HD Canvas with anti-aliasing simulation
        self.canvas = tk.Canvas(
            viz_frame,
            width=280,
            height=280,
            bg=self.colors['bg_deep'],
            highlightthickness=0
        )
        self.canvas.pack()
        
        self.setup_hd_elements()
        
        # Status with modern typography
        self.status_label = tk.Label(
            viz_frame,
            text="Ready",
            font=('Arial', 14, 'normal'),
            fg=self.colors['success'],
            bg=self.colors['bg_deep']
        )
        self.status_label.pack(pady=(15, 0))
        
    def setup_hd_elements(self):
        """Setup HD quality circular elements"""
        self.center_x = 140
        self.center_y = 140
        
        # Outer glow rings (multiple layers for depth)
        for i in range(3):
            radius = 110 + (i * 15)
            opacity = 30 - (i * 8)
            self.canvas.create_oval(
                self.center_x - radius, self.center_y - radius,
                self.center_x + radius, self.center_y + radius,
                outline=self.colors['accent_primary'],
                width=2,
                fill='',
                stipple='gray50'
            )
        
        # Main microphone circle with gradient effect (simulated)
        self.mic_radius = 60
        
        # Create gradient layers
        for i in range(10):
            r = self.mic_radius - (i * 2)
            alpha = 255 - (i * 20)
            self.canvas.create_oval(
                self.center_x - r, self.center_y - r,
                self.center_x + r, self.center_y + r,
                fill=self.colors['accent_primary'],
                outline='',
                stipple='gray75' if i > 3 else ''
            )
        
        self.mic_circle = self.canvas.create_oval(
            self.center_x - self.mic_radius,
            self.center_y - self.mic_radius,
            self.center_x + self.mic_radius,
            self.center_y + self.mic_radius,
            fill=self.colors['accent_primary'],
            outline=self.colors['accent_glow'],
            width=3
        )
        
        # HD Microphone icon
        self.mic_icon = self.canvas.create_text(
            self.center_x, self.center_y,
            text="🎙",
            font=('Arial', 36),
            fill='white'
        )
        
        # Create HD audio bars (more bars, smoother)
        self.audio_bars = []
        num_bars = 48
        
        for i in range(num_bars):
            angle = (i * 360 / num_bars) * math.pi / 180
            
            inner_radius = 80
            outer_radius = 105
            
            x1 = self.center_x + inner_radius * math.cos(angle)
            y1 = self.center_y + inner_radius * math.sin(angle)
            x2 = self.center_x + outer_radius * math.cos(angle)
            y2 = self.center_y + outer_radius * math.sin(angle)
            
            bar = self.canvas.create_line(
                x1, y1, x2, y2,
                width=4,
                fill=self.colors['bg_elevated'],
                capstyle='round',
                smooth=True
            )
            self.audio_bars.append(bar)
        
        # Initialize particles for visual effects
        self.init_particles()
            
    def init_particles(self):
        """Initialize particle system for ambient effects"""
        for i in range(20):
            particle = {
                'x': self.center_x + random.uniform(-100, 100),
                'y': self.center_y + random.uniform(-100, 100),
                'vx': random.uniform(-0.5, 0.5),
                'vy': random.uniform(-0.5, 0.5),
                'radius': random.uniform(1, 3),
                'item': None
            }
            
            particle['item'] = self.canvas.create_oval(
                particle['x'] - particle['radius'],
                particle['y'] - particle['radius'],
                particle['x'] + particle['radius'],
                particle['y'] + particle['radius'],
                fill=self.colors['accent_glow'],
                outline='',
                stipple='gray50'
            )
            
            self.particles.append(particle)
            
    def create_glass_text_displays(self):
        """Glassmorphic text displays"""
        text_container = tk.Frame(self.main_frame, bg=self.colors['bg_deep'])
        text_container.pack(fill='x', padx=10, pady=15)
        
        # Speech input card
        speech_card = tk.Frame(
            text_container,
            bg=self.colors['bg_card'],
            relief='flat',
            bd=0
        )
        speech_card.pack(fill='x', pady=(0, 12))
        
        # Add subtle border effect
        border_frame = tk.Frame(speech_card, bg=self.colors['accent_primary'], height=2)
        border_frame.pack(fill='x')
        
        inner = tk.Frame(speech_card, bg=self.colors['bg_card'])
        inner.pack(fill='both', expand=True, padx=20, pady=15)
        
        label = tk.Label(
            inner,
            text="YOUR INPUT",
            font=('Arial', 9, 'bold'),
            fg=self.colors['text_dim'],
            bg=self.colors['bg_card'],
            anchor='w'
        )
        label.pack(fill='x', pady=(0, 8))
        
        self.speech_text = tk.Label(
            inner,
            text="Press the button to start listening...",
            font=('Arial', 13),
            fg=self.colors['text_white'],
            bg=self.colors['bg_card'],
            anchor='w',
            wraplength=500,
            justify='left'
        )
        self.speech_text.pack(fill='x')
        
        # Response card
        response_card = tk.Frame(
            text_container,
            bg=self.colors['bg_card'],
            relief='flat',
            bd=0
        )
        response_card.pack(fill='x')
        
        border_frame2 = tk.Frame(response_card, bg=self.colors['speaking'], height=2)
        border_frame2.pack(fill='x')
        
        inner2 = tk.Frame(response_card, bg=self.colors['bg_card'])
        inner2.pack(fill='both', expand=True, padx=20, pady=15)
        
        label2 = tk.Label(
            inner2,
            text="ASSISTANT RESPONSE",
            font=('Arial', 9, 'bold'),
            fg=self.colors['text_dim'],
            bg=self.colors['bg_card'],
            anchor='w'
        )
        label2.pack(fill='x', pady=(0, 8))
        
        self.response_text_widget = tk.Label(
            inner2,
            text="Ready to assist with your voice commands...",
            font=('Arial', 13),
            fg=self.colors['accent_bright'],
            bg=self.colors['bg_card'],
            anchor='w',
            wraplength=500,
            justify='left'
        )
        self.response_text_widget.pack(fill='x')
        
    def create_premium_controls(self):
        """Premium control buttons - highly visible"""
        controls = tk.Frame(self.main_frame, bg=self.colors['bg_deep'])
        controls.pack(fill='x', pady=20)
        
        # Add a separator line for visibility
        separator = tk.Frame(controls, bg='#FFFFFF', height=2)
        separator.pack(fill='x', pady=(0, 20))
        
        # Main action button with high contrast
        btn_frame = tk.Frame(controls, bg=self.colors['bg_deep'])
        btn_frame.pack()
        
        self.listen_button = tk.Button(
            btn_frame,
            text="🎙️ START LISTENING",
            font=('Arial', 18, 'bold'),
            fg='#FFFFFF',
            bg='#FF4444',  # Bright red for maximum visibility
            activebackground='#CC0000',
            relief='raised',
            bd=3,
            padx=60,
            pady=20,
            cursor='hand2',
            command=self.toggle_listening
        )
        self.listen_button.pack(pady=10)
        
        # Secondary controls with high contrast background
        secondary = tk.Frame(controls, bg='#FFFFFF', relief='solid', bd=2)
        secondary.pack(pady=(15, 0), padx=50)
        
        # Add title for control section
        controls_title = tk.Label(
            secondary,
            text="CONTROLS",
            font=('Arial', 12, 'bold'),
            fg='#000000',
            bg='#FFFFFF'
        )
        controls_title.pack(pady=10)
        
        # Button container
        btn_container = tk.Frame(secondary, bg='#FFFFFF')
        btn_container.pack(pady=10)
        
        # Test button with bright colors
        self.test_button = tk.Button(
            btn_container,
            text="🔊 TEST VOICE",
            font=('Arial', 14, 'bold'),
            fg='#FFFFFF',
            bg='#00AA00',  # Bright green
            activebackground='#008800',
            relief='raised',
            bd=2,
            padx=30,
            pady=15,
            cursor='hand2',
            command=self.test_tts
        )
        self.test_button.pack(side='left', padx=10)
        
        # Stop button with bright colors
        self.stop_button = tk.Button(
            btn_container,
            text="⏹️ STOP",
            font=('Arial', 14, 'bold'),
            fg='#FFFFFF',
            bg='#FF8800',  # Bright orange
            activebackground='#CC6600',
            relief='raised',
            bd=2,
            padx=30,
            pady=15,
            cursor='hand2',
            command=self.stop_speaking
        )
        self.stop_button.pack(side='left', padx=10)
        
        # Face recognition controls (if available)
        if FACE_AUTH_AVAILABLE and self.face_auth:
            face_container = tk.Frame(btn_container, bg='#FFFFFF')
            face_container.pack(pady=(10, 0))
            
            # Face authentication status
            self.face_status_label = tk.Label(
                face_container,
                text="Face: Not Authenticated",
                font=('Arial', 12, 'bold'),
                fg='#FF0000',
                bg='#FFFFFF'
            )
            self.face_status_label.pack(pady=5)
            
            # Face recognition button
            self.face_auth_button = tk.Button(
                face_container,
                text="👤 AUTHENTICATE FACE",
                font=('Arial', 14, 'bold'),
                fg='#FFFFFF',
                bg='#0066FF',  # Bright blue
                activebackground='#0044CC',
                relief='raised',
                bd=2,
                padx=30,
                pady=15,
                cursor='hand2',
                command=self.authenticate_face
            )
            self.face_auth_button.pack(pady=5)
            
            # Train face button
            self.train_face_button = tk.Button(
                face_container,
                text="📷 TRAIN FACE",
                font=('Arial', 12, 'bold'),
                fg='#FFFFFF',
                bg='#9933CC',  # Purple
                activebackground='#7722AA',
                relief='raised',
                bd=2,
                padx=20,
                pady=10,
                cursor='hand2',
                command=self.train_face
            )
            self.train_face_button.pack(pady=5)
        
    def create_footer(self):
        """Premium footer"""
        footer = tk.Frame(self.main_frame, bg=self.colors['bg_deep'])
        footer.pack(side='bottom', fill='x', pady=(15, 0))
        
        # Close button
        close_btn = tk.Button(
            footer,
            text="✕",
            font=('Arial', 18),
            fg=self.colors['text_gray'],
            bg=self.colors['bg_deep'],
            activebackground=self.colors['bg_card'],
            relief='flat',
            bd=0,
            padx=12,
            pady=5,
            cursor='hand2',
            command=self.close_application
        )
        close_btn.pack(side='right')
        
        # Version
        version = tk.Label(
            footer,
            text="VoxAI Premium v3.0",
            font=('Arial', 9),
            fg=self.colors['text_dim'],
            bg=self.colors['bg_deep']
        )
        version.pack(side='left')
        
    def setup_animations(self):
        """Setup animation loops"""
        self.animation_running = True
        self.animate_mic_levels()
        self.animate_particles()
        
    def animate_mic_levels(self):
        """Smooth animation for mic visualization"""
        if not self.animation_running:
            return
            
        if self.is_listening:
            base = 0.5
            wave1 = 0.25 * math.sin(time.time() * 5)
            wave2 = 0.15 * math.sin(time.time() * 8)
            noise = random.uniform(-0.1, 0.1)
            self.mic_level = max(0, min(1, base + wave1 + wave2 + noise))
        elif self.is_speaking:
            speaking_wave = 0.75 + 0.2 * math.sin(time.time() * 12)
            self.mic_level = max(0, min(1, speaking_wave))
        else:
            self.mic_level = max(0, self.mic_level - 0.05)
            
        self.update_hd_visualization()
        self.root.after(30, self.animate_mic_levels)
        
    def animate_particles(self):
        """Animate ambient particles"""
        if not self.animation_running:
            return
            
        for particle in self.particles:
            # Update position
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            
            # Bounce off boundaries
            if particle['x'] < self.center_x - 100 or particle['x'] > self.center_x + 100:
                particle['vx'] *= -1
            if particle['y'] < self.center_y - 100 or particle['y'] > self.center_y + 100:
                particle['vy'] *= -1
            
            # Update canvas
            self.canvas.coords(
                particle['item'],
                particle['x'] - particle['radius'],
                particle['y'] - particle['radius'],
                particle['x'] + particle['radius'],
                particle['y'] + particle['radius']
            )
            
        self.root.after(50, self.animate_particles)
        
    def update_hd_visualization(self):
        """Update HD visualization"""
        try:
            if self.is_speaking:
                mic_color = self.colors['speaking']
                icon_text = "🔊"
            elif self.is_listening:
                mic_color = self.colors['accent_primary']
                icon_text = "🎙"
            else:
                mic_color = self.colors['bg_elevated']
                icon_text = "🎙"
            
            self.canvas.itemconfig(self.mic_circle, fill=mic_color)
            self.canvas.itemconfig(self.mic_icon, text=icon_text)
            
            # Update audio bars
            active_bars = int(self.mic_level * len(self.audio_bars))
            
            for i, bar in enumerate(self.audio_bars):
                if i < active_bars:
                    intensity = i / len(self.audio_bars)
                    
                    if self.is_speaking:
                        color = self.colors['speaking']
                    elif intensity < 0.5:
                        color = self.colors['success']
                    elif intensity < 0.75:
                        color = self.colors['warning']
                    else:
                        color = self.colors['error']
                    
                    width = 4 + int(2 * math.sin(time.time() * 10 + i * 0.2))
                    self.canvas.itemconfig(bar, fill=color, width=max(2, width))
                else:
                    self.canvas.itemconfig(bar, fill=self.colors['bg_elevated'], width=2)
                    
        except Exception as e:
            print(f"Animation error: {e}")
                
    def toggle_listening(self):
        """Toggle listening state"""
        if self.is_speaking:
            return
            
        self.is_listening = not self.is_listening
        
        if self.is_listening:
            self.listen_button.configure(text="● LISTENING...")
            self.status_label.configure(text="Listening", fg=self.colors['warning'])
            self.speech_text.configure(text="Listening for your command...")
            threading.Thread(target=self.listen_for_speech, daemon=True).start()
        else:
            self.listen_button.configure(text="● START LISTENING")
            self.status_label.configure(text="Ready", fg=self.colors['success'])
            
    def start_listening_auto(self):
        """Auto-start listening"""
        if not self.is_listening and not self.is_speaking:
            print("🎙️ Auto-starting...")
            self.is_listening = True
            self.listen_button.configure(text="● LISTENING...")
            self.status_label.configure(text="Listening", fg=self.colors['warning'])
            self.speech_text.configure(text="Listening for your command...")
            threading.Thread(target=self.listen_for_speech, daemon=True).start()
            
    def listen_for_speech(self):
        """Listen for speech input"""
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=8)
                
            if not self.is_listening:
                return
                
            print("🔄 Processing...")
            try:
                command = self.recognizer.recognize_google(audio).lower()
                print(f"🗣️ Recognized: {command}")
                
                self.root.after(0, lambda: self.update_speech_text(command))
                
                if VOICE_CONTROL_AVAILABLE:
                    print(f"🎯 Processing: {command}")
                    success = process_general_command(command)
                    response = "Command executed!" if success else f"Understood '{command}' but couldn't execute it."
                else:
                    response = f"I heard: {command}"
                
                self.root.after(0, lambda: self.update_response_text(response))
                self.root.after(0, lambda: self.speak_text(response, resume_listening=True))
                
            except sr.UnknownValueError:
                error = "Sorry, couldn't understand. Please try again."
                self.root.after(0, lambda: self.update_speech_text("Could not understand"))
                self.root.after(0, lambda: self.update_response_text(error))
                self.root.after(0, lambda: self.speak_text(error, resume_listening=True))
            except sr.RequestError:
                error = "Service error. Check your connection."
                self.root.after(0, lambda: self.update_response_text(error))
                self.root.after(0, lambda: self.speak_text(error, resume_listening=True))
                
        except Exception as e:
            print(f"❌ Error: {e}")
            error = "Microphone error. Check settings."
            self.root.after(0, lambda: self.update_response_text(error))
            self.root.after(0, lambda: self.speak_text(error, resume_listening=True))
        finally:
            # Set listening to false to allow auto-resume to handle it
            self.is_listening = False
            self.listen_button.configure(text="🎙️ START LISTENING")
            print("🎯 Listening session ended")
                
    def test_tts(self):
        """Test TTS"""
        messages = [
            "Hello! Voice recognition is working perfectly!",
            "I'm ready to assist you with various commands.",
            "Try saying things like 'open calculator' or 'what time is it'.",
        ]
        msg = random.choice(messages)
        self.update_response_text(msg)
        self.speak_text(msg)
        
    def stop_speaking(self):
        """Stop TTS"""
        if self.tts_engine:
            try:
                self.tts_engine.stop()
            except:
                pass
        self.is_speaking = False
        self.update_speaking_status(False)
        
    def update_speech_text(self, text):
        """Update speech display"""
        self.speech_text.configure(text=text)
        
    def update_response_text(self, text):
        """Update response display"""
        self.response_text_widget.configure(text=text)
        
    def close_application(self):
        """Close application"""
        self.animation_running = False
        self.stop_speaking()
        self.root.quit()
    
    def authenticate_face(self):
        """Authenticate user using face recognition"""
        if not self.face_auth:
            self.speak_text("Face authentication is not available.")
            return
            
        try:
            self.face_auth_button.configure(text="🔍 SCANNING...", state='disabled')
            self.update_status_text("Authenticating face...")
            
            # Start face verification in a separate thread to avoid blocking GUI
            threading.Thread(target=self._face_auth_worker, daemon=True).start()
            
        except Exception as e:
            print(f"❌ Face authentication error: {e}")
            self.speak_text("Face authentication failed. Please try again.")
            self.face_auth_button.configure(text="👤 AUTHENTICATE FACE", state='normal')
    
    def _face_auth_worker(self):
        """Worker thread for face authentication"""
        try:
            result = self.face_auth.verify_face()
            
            if result:
                self.face_authenticated = True
                self.root.after(0, lambda: self.face_status_label.configure(
                    text="Face: ✅ Authenticated", fg='#00AA00'
                ))
                self.root.after(0, lambda: self.speak_text(
                    "Face authentication successful! Welcome back!"
                ))
                self.root.after(0, lambda: self.update_status_text("Face authenticated successfully"))
            else:
                self.face_authenticated = False
                self.root.after(0, lambda: self.face_status_label.configure(
                    text="Face: ❌ Not Authenticated", fg='#FF0000'
                ))
                self.root.after(0, lambda: self.speak_text(
                    "Face authentication failed. Access denied."
                ))
                self.root.after(0, lambda: self.update_status_text("Face authentication failed"))
                
        except Exception as e:
            print(f"❌ Face authentication worker error: {e}")
            self.root.after(0, lambda: self.speak_text(
                "Face authentication system error."
            ))
        finally:
            self.root.after(0, lambda: self.face_auth_button.configure(
                text="👤 AUTHENTICATE FACE", state='normal'
            ))
    
    def train_face(self):
        """Train face recognition with new samples"""
        if not self.face_auth:
            self.speak_text("Face training is not available.")
            return
            
        try:
            self.train_face_button.configure(text="📸 TRAINING...", state='disabled')
            self.update_status_text("Training face recognition...")
            self.speak_text("Look at the camera. Training your face now.")
            
            # Start face training in a separate thread
            threading.Thread(target=self._face_train_worker, daemon=True).start()
            
        except Exception as e:
            print(f"❌ Face training error: {e}")
            self.speak_text("Face training failed. Please try again.")
            self.train_face_button.configure(text="📷 TRAIN FACE", state='normal')
    
    def _face_train_worker(self):
        """Worker thread for face training"""
        try:
            result = self.face_auth.train_face()
            
            if result:
                self.root.after(0, lambda: self.speak_text(
                    "Face training completed successfully! You can now authenticate."
                ))
                self.root.after(0, lambda: self.update_status_text("Face training completed"))
            else:
                self.root.after(0, lambda: self.speak_text(
                    "Face training failed. Please try again in good lighting."
                ))
                self.root.after(0, lambda: self.update_status_text("Face training failed"))
                
        except Exception as e:
            print(f"❌ Face training worker error: {e}")
            self.root.after(0, lambda: self.speak_text(
                "Face training system error."
            ))
        finally:
            self.root.after(0, lambda: self.train_face_button.configure(
                text="📷 TRAIN FACE", state='normal'
            ))
        
    def run(self):
        """Start the application"""
        print("✨ VoxAI Premium Voice Assistant")
        print("=" * 50)
        print("🎨 Ultra-modern HD interface")
        print("📊 Advanced audio visualization")
        print("🎙️ Real-time speech recognition")
        print("🔊 Natural text-to-speech")
        print("💎 Glassmorphic design elements")
        print(f"{'✅' if VOICE_CONTROL_AVAILABLE else '❌'} Voice control integration")
        print(f"{'✅' if FACE_AUTH_AVAILABLE else '❌'} Face authentication system")
        print("\n🎯 Click START LISTENING to begin!")
        
        self.root.mainloop()

if __name__ == "__main__":
    gui = VoiceAssistantGUI()
    gui.run()
