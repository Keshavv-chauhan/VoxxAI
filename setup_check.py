"""
HackCBS Project Setup and Diagnostics
Checks dependencies, fixes common issues, and provides setup guidance.
"""

import sys
import subprocess
import importlib
import os

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 7:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} is too old")
        print("   📦 Please upgrade to Python 3.7 or newer")
        return False

def check_dependency(module_name, package_name=None, optional=False):
    """Check if a dependency is available"""
    if package_name is None:
        package_name = module_name
    
    try:
        importlib.import_module(module_name)
        status = "✅"
        message = f"Available"
    except ImportError:
        if optional:
            status = "⚠️"
            message = f"Optional - not installed"
        else:
            status = "❌"
            message = f"Missing - install with: pip install {package_name}"
    
    print(f"   {status} {module_name}: {message}")
    return status == "✅"

def check_core_dependencies():
    """Check core dependencies required for basic functionality"""
    print("\n🔧 Checking core dependencies...")
    
    core_deps = [
        ("numpy", "numpy"),
        ("cv2", "opencv-python"),
        ("cvlib", "cvlib"),
        ("speech_recognition", "SpeechRecognition"),
        ("pyttsx3", "pyttsx3"),
        ("pycaw", "pycaw"),
        ("comtypes", "comtypes"),
    ]
    
    all_available = True
    for module, package in core_deps:
        if not check_dependency(module, package):
            all_available = False
    
    return all_available

def check_ml_dependencies():
    """Check ML/AI dependencies for advanced features"""
    print("\n🤖 Checking ML/AI dependencies (optional)...")
    
    ml_deps = [
        ("torch", "torch"),
        ("transformers", "transformers"),
        ("datasets", "datasets"),
        ("librosa", "librosa"),
        ("soundfile", "soundfile"),
        ("scipy", "scipy"),
    ]
    
    available_count = 0
    for module, package in ml_deps:
        if check_dependency(module, package, optional=True):
            available_count += 1
    
    print(f"   📊 {available_count}/{len(ml_deps)} ML dependencies available")
    return available_count

def check_file_structure():
    """Check if required files exist"""
    print("\n📁 Checking file structure...")
    
    required_files = [
        "Test.py",
        "audio_control_fixed.py",
        "face_auth.py",
        "requirements.txt",
    ]
    
    optional_files = [
        "audio_only.py",
        "enhance_audio_fixed.py",
        "voice_auth/verify_voice_fixed.py",
        "data/sample_data.json",
    ]
    
    all_present = True
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - Missing required file")
            all_present = False
    
    for file in optional_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ⚠️ {file} - Optional file not found")
    
    return all_present

def install_minimal_requirements():
    """Install minimal requirements"""
    print("\n📦 Installing minimal requirements...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements_minimal.txt"
        ])
        print("   ✅ Minimal requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to install requirements: {e}")
        return False
    except FileNotFoundError:
        print("   ❌ requirements_minimal.txt not found")
        return False

def run_basic_tests():
    """Run basic functionality tests"""
    print("\n🧪 Running basic tests...")
    
    try:
        # Test audio control import
        import audio_control_fixed as ac
        print("   ✅ Audio control module loaded")
        
        # Test speech engine
        ac.init_speech_engine()
        print("   ✅ Speech engine initialized")
        
        # Test face auth import
        try:
            from face_auth import FaceAuth
            print("   ✅ Face authentication module loaded")
        except ImportError:
            print("   ⚠️ Face authentication not available")
        
        return True
    except Exception as e:
        print(f"   ❌ Basic tests failed: {e}")
        return False

def provide_recommendations():
    """Provide setup recommendations"""
    print("\n💡 Setup Recommendations:")
    print("=" * 40)
    
    print("1. Basic Setup (Audio Control Only):")
    print("   pip install -r requirements_minimal.txt")
    print("   python Test.py")
    
    print("\n2. Full Setup (with ML Features):")
    print("   pip install -r requirements_minimal.txt")
    print("   pip install -r requirements_ml.txt")
    
    print("\n3. Audio-Only Mode:")
    print("   python audio_only.py")
    
    print("\n4. Test Individual Components:")
    print("   python audio_control_fixed.py")
    print("   python face_auth.py")
    
    print("\n5. Troubleshooting:")
    print("   - Update pip: python -m pip install --upgrade pip")
    print("   - Use virtual environment: python -m venv .venv")
    print("   - Check Python version: python --version")

def main():
    """Main diagnostic function"""
    print("🚀 HackCBS Project Diagnostics")
    print("=" * 40)
    
    # Check Python version
    python_ok = check_python_version()
    
    # Check file structure
    files_ok = check_file_structure()
    
    # Check dependencies
    core_ok = check_core_dependencies()
    ml_count = check_ml_dependencies()
    
    # Summary
    print("\n📊 Summary:")
    print("=" * 20)
    print(f"Python Version: {'✅' if python_ok else '❌'}")
    print(f"File Structure: {'✅' if files_ok else '❌'}")
    print(f"Core Dependencies: {'✅' if core_ok else '❌'}")
    print(f"ML Dependencies: {ml_count}/6 available")
    
    # Recommendations
    if not core_ok:
        print("\n⚡ Quick Fix:")
        response = input("Install minimal requirements now? (y/n): ")
        if response.lower() == 'y':
            install_minimal_requirements()
            print("\nRe-checking dependencies...")
            core_ok = check_core_dependencies()
    
    if core_ok:
        print("\n✅ Ready to run basic audio control!")
        print("   Try: python Test.py")
        run_basic_tests()
    
    provide_recommendations()

if __name__ == "__main__":
    main()