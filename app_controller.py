"""
Application-specific automation module.
Controls calculator, notepad, and other applications via voice commands.
"""

import pyautogui
import pygetwindow as gw
import time
import re
import subprocess
import os
from typing import Dict, List, Optional

# Configure pyautogui
pyautogui.PAUSE = 0.5
pyautogui.FAILSAFE = True

class ApplicationController:
    def __init__(self):
        """Initialize application controller"""
        self.active_app = None
        self.app_windows = {}
        self.calculator_state = {"last_result": 0, "memory": 0}
        
    def get_active_window(self):
        """Get the currently active window"""
        try:
            return gw.getActiveWindow()
        except:
            return None
    
    def find_window_by_title(self, title_keywords: List[str]) -> Optional[object]:
        """Find window by title keywords"""
        try:
            windows = gw.getAllWindows()
            for window in windows:
                if window.title and any(keyword.lower() in window.title.lower() for keyword in title_keywords):
                    return window
        except:
            pass
        return None
    
    def focus_window(self, window):
        """Focus on a specific window"""
        try:
            if window and not window.isMinimized:
                window.activate()
                time.sleep(0.5)
                return True
        except:
            pass
        return False
    
    def detect_active_application(self):
        """Detect which application is currently active"""
        window = self.get_active_window()
        if not window or not window.title:
            return "unknown"
        
        title = window.title.lower()
        
        if "calculator" in title:
            return "calculator"
        elif "notepad" in title or "text editor" in title:
            return "notepad"
        elif "word" in title:
            return "word"
        elif "excel" in title:
            return "excel"
        elif "chrome" in title or "firefox" in title or "edge" in title:
            return "browser"
        else:
            return "other"
    
    def calculator_operations(self, command: str) -> bool:
        """Handle calculator-specific commands"""
        try:
            # Find calculator window
            calc_window = self.find_window_by_title(["calculator", "calc"])
            if not calc_window:
                print("❌ Calculator not found. Please open calculator first.")
                return False
            
            # Focus on calculator
            if not self.focus_window(calc_window):
                print("❌ Could not focus on calculator")
                return False
            
            # Parse mathematical expressions
            if any(op in command for op in ["plus", "add", "+"]):
                return self._handle_calculator_operation(command, "addition")
            elif any(op in command for op in ["minus", "subtract", "-"]):
                return self._handle_calculator_operation(command, "subtraction")
            elif any(op in command for op in ["times", "multiply", "×", "*"]):
                return self._handle_calculator_operation(command, "multiplication")
            elif any(op in command for op in ["divide", "divided by", "÷", "/"]):
                return self._handle_calculator_operation(command, "division")
            elif "equals" in command or "calculate" in command or "result" in command:
                pyautogui.press('enter')
                print("✅ Pressed equals")
                return True
            elif "clear" in command:
                pyautogui.press('escape')
                print("✅ Calculator cleared")
                return True
            elif "square" in command:
                pyautogui.hotkey('ctrl', 'shift', '2')
                print("✅ Square operation")
                return True
            else:
                # Try to extract and input numbers
                numbers = re.findall(r'\d+(?:\.\d+)?', command)
                if numbers:
                    for num in numbers:
                        self._type_number(num)
                    return True
            
            return False
            
        except Exception as e:
            print(f"❌ Calculator operation failed: {e}")
            return False
    
    def _handle_calculator_operation(self, command: str, operation: str) -> bool:
        """Handle specific calculator operations"""
        try:
            # Extract numbers from command
            numbers = re.findall(r'\d+(?:\.\d+)?', command)
            
            if len(numbers) >= 2:
                # Type first number
                self._type_number(numbers[0])
                
                # Type operator
                if operation == "addition":
                    pyautogui.press('+')
                elif operation == "subtraction":
                    pyautogui.press('-')
                elif operation == "multiplication":
                    pyautogui.press('*')
                elif operation == "division":
                    pyautogui.press('/')
                
                # Type second number
                self._type_number(numbers[1])
                
                # Press equals
                pyautogui.press('enter')
                
                print(f"✅ Calculated: {numbers[0]} {operation} {numbers[1]}")
                return True
            else:
                print("❌ Need two numbers for calculation")
                return False
                
        except Exception as e:
            print(f"❌ Operation failed: {e}")
            return False
    
    def _type_number(self, number: str):
        """Type a number in calculator"""
        for digit in number:
            if digit.isdigit():
                pyautogui.press(digit)
            elif digit == '.':
                pyautogui.press('.')
            time.sleep(0.1)
    
    def notepad_operations(self, command: str) -> bool:
        """Handle notepad-specific commands"""
        try:
            # Find notepad window
            notepad_window = self.find_window_by_title(["notepad", "text editor", "untitled"])
            if not notepad_window:
                print("❌ Notepad not found. Please open notepad first.")
                return False
            
            # Focus on notepad
            if not self.focus_window(notepad_window):
                print("❌ Could not focus on notepad")
                return False
            
            # Handle specific commands
            if "write" in command or "type" in command:
                # Extract text to write (everything after "write" or "type")
                if "write" in command:
                    text_to_type = command.split("write", 1)[1].strip()
                else:
                    text_to_type = command.split("type", 1)[1].strip()
                
                if text_to_type:
                    pyautogui.write(text_to_type)
                    print(f"✅ Typed: {text_to_type}")
                    return True
                else:
                    print("❌ No text specified to write")
                    return False
            
            elif "new line" in command or "enter" in command:
                pyautogui.press('enter')
                print("✅ New line added")
                return True
            
            elif "save" in command:
                pyautogui.hotkey('ctrl', 's')
                print("✅ Save command sent")
                return True
            
            elif "select all" in command:
                pyautogui.hotkey('ctrl', 'a')
                print("✅ Selected all text")
                return True
            
            elif "copy" in command:
                pyautogui.hotkey('ctrl', 'c')
                print("✅ Copied text")
                return True
            
            elif "paste" in command:
                pyautogui.hotkey('ctrl', 'v')
                print("✅ Pasted text")
                return True
            
            elif "undo" in command:
                pyautogui.hotkey('ctrl', 'z')
                print("✅ Undo")
                return True
            
            elif "clear" in command or "delete all" in command:
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('delete')
                print("✅ Cleared all text")
                return True
            
            else:
                # If no specific command, just type the entire command as text
                pyautogui.write(command)
                print(f"✅ Typed: {command}")
                return True
                
        except Exception as e:
            print(f"❌ Notepad operation failed: {e}")
            return False
    
    def browser_operations(self, command: str) -> bool:
        """Handle browser-specific commands"""
        try:
            # Find browser window
            browser_window = self.find_window_by_title(["chrome", "firefox", "edge", "browser"])
            if not browser_window:
                print("❌ Browser not found. Please open a browser first.")
                return False
            
            # Focus on browser
            if not self.focus_window(browser_window):
                print("❌ Could not focus on browser")
                return False
            
            if "search" in command or "google" in command:
                # Extract search term
                if "search" in command:
                    search_term = command.split("search", 1)[1].strip()
                elif "google" in command:
                    search_term = command.split("google", 1)[1].strip()
                
                if search_term:
                    # Focus on address bar
                    pyautogui.hotkey('ctrl', 'l')
                    time.sleep(0.5)
                    pyautogui.write(f"https://www.google.com/search?q={search_term.replace(' ', '+')}")
                    pyautogui.press('enter')
                    print(f"✅ Searching for: {search_term}")
                    return True
            
            elif "new tab" in command:
                pyautogui.hotkey('ctrl', 't')
                print("✅ Opened new tab")
                return True
            
            elif "close tab" in command:
                pyautogui.hotkey('ctrl', 'w')
                print("✅ Closed tab")
                return True
            
            elif "refresh" in command or "reload" in command:
                pyautogui.press('f5')
                print("✅ Page refreshed")
                return True
            
            elif "back" in command:
                pyautogui.hotkey('alt', 'left')
                print("✅ Went back")
                return True
            
            elif "forward" in command:
                pyautogui.hotkey('alt', 'right')
                print("✅ Went forward")
                return True
                
        except Exception as e:
            print(f"❌ Browser operation failed: {e}")
            return False
    
    def handle_application_command(self, command: str) -> bool:
        """Main handler for application-specific commands"""
        # Detect active application
        active_app = self.detect_active_application()
        print(f"🎯 Detected active application: {active_app}")
        
        # Route command to appropriate handler
        if active_app == "calculator":
            return self.calculator_operations(command)
        elif active_app == "notepad":
            return self.notepad_operations(command)
        elif active_app == "browser":
            return self.browser_operations(command)
        else:
            # Try to handle as general text input for other applications
            return self._handle_general_application(command)
    
    def _handle_general_application(self, command: str) -> bool:
        """Handle commands for other applications"""
        try:
            if "type" in command or "write" in command:
                if "type" in command:
                    text_to_type = command.split("type", 1)[1].strip()
                elif "write" in command:
                    text_to_type = command.split("write", 1)[1].strip()
                
                if text_to_type:
                    pyautogui.write(text_to_type)
                    print(f"✅ Typed: {text_to_type}")
                    return True
            
            elif "enter" in command:
                pyautogui.press('enter')
                print("✅ Pressed Enter")
                return True
            
            elif "tab" in command:
                pyautogui.press('tab')
                print("✅ Pressed Tab")
                return True
            
            elif "escape" in command:
                pyautogui.press('escape')
                print("✅ Pressed Escape")
                return True
                
        except Exception as e:
            print(f"❌ General application command failed: {e}")
            return False
        
        return False

# Global application controller instance
app_controller = ApplicationController()

def handle_app_specific_command(command: str) -> bool:
    """Handle application-specific voice commands"""
    return app_controller.handle_application_command(command)

if __name__ == "__main__":
    # Test application controller
    print("🎮 Application Controller Test")
    print("=" * 30)
    
    controller = ApplicationController()
    
    # Test commands
    test_commands = [
        "calculator add 5 plus 3",
        "notepad write hello world",
        "browser search python programming",
    ]
    
    print("Available commands:")
    print("Calculator: 'add 5 plus 3', 'multiply 4 times 6', 'clear', 'equals'")
    print("Notepad: 'write hello world', 'new line', 'save', 'clear'")
    print("Browser: 'search python', 'new tab', 'refresh', 'back'")
    print("General: 'type hello', 'enter', 'tab'")
    
    # Show active application
    active = controller.detect_active_application()
    print(f"\nCurrent active application: {active}")