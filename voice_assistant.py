"""
Simple voice recognition and AI assistant.
Compatible with Python 3.12+
"""
import os
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import queue
import time

# Initialize queues for thread communication
message_queue = queue.Queue()
command_queue = queue.Queue()

class VoiceAssistant:
    def __init__(self):
        self.setup_gui()
        self.is_listening = False
        
    def setup_gui(self):
        """Initialize the GUI"""
        self.root = tk.Tk()
        self.root.title("Voice Assistant")
        self.root.geometry("600x400")
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Add output text area
        self.output_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, height=15)
        self.output_area.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Add control buttons
        ttk.Button(main_frame, text="Start Listening", command=self.start_listening).grid(row=1, column=0, pady=5)
        ttk.Button(main_frame, text="Stop", command=self.stop_listening).grid(row=1, column=1, pady=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Start message processing
        self.root.after(100, self.process_messages)
    
    def log_message(self, message):
        """Add message to output area"""
        message_queue.put(message)
    
    def process_messages(self):
        """Process messages from queue"""
        try:
            while True:
                message = message_queue.get_nowait()
                self.output_area.insert(tk.END, message + "\n")
                self.output_area.see(tk.END)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_messages)
    
    def start_listening(self):
        """Start voice recognition"""
        if not self.is_listening:
            self.is_listening = True
            self.log_message("Starting voice recognition...")
            threading.Thread(target=self.listen_loop, daemon=True).start()
    
    def stop_listening(self):
        """Stop voice recognition"""
        if self.is_listening:
            self.is_listening = False
            self.log_message("Stopping voice recognition...")
    
    def listen_loop(self):
        """Main voice recognition loop"""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            mic = sr.Microphone()
            
            with mic as source:
                self.log_message("Adjusting for ambient noise... Please wait.")
                recognizer.adjust_for_ambient_noise(source)
                self.log_message("Ready! Listening for speech...")
                
                while self.is_listening:
                    try:
                        audio = recognizer.listen(source, timeout=1, phrase_time_limit=5)
                        self.log_message("Processing speech...")
                        text = recognizer.recognize_google(audio)
                        self.log_message(f"You said: {text}")
                        self.process_command(text)
                        
                    except sr.WaitTimeoutError:
                        continue
                    except sr.UnknownValueError:
                        self.log_message("Could not understand audio")
                    except Exception as e:
                        self.log_message(f"Error: {str(e)}")
                        if not self.is_listening:
                            break
                        time.sleep(1)
                        
        except Exception as e:
            self.log_message(f"Critical error: {str(e)}")
            self.is_listening = False
    
    def process_command(self, text):
        """Process recognized text as a command"""
        text = text.lower()
        
        if "hello" in text or "hi" in text:
            self.log_message("Assistant: Hello! How can I help you?")
        elif "goodbye" in text or "bye" in text:
            self.log_message("Assistant: Goodbye!")
            self.stop_listening()
        elif "what time" in text:
            current_time = time.strftime("%I:%M %p")
            self.log_message(f"Assistant: It's {current_time}")
        else:
            self.log_message("Assistant: I heard you but I'm not sure how to help with that.")
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()