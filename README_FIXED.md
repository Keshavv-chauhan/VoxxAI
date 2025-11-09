# HackCBS - Voice-Controlled Face Authentication System

A comprehensive voice-controlled system with face detection, audio control, and optional ML features.

## 🚀 Quick Start

### Option 1: Basic Audio Control (Recommended)
```bash
# Install minimal dependencies
pip install -r requirements_minimal.txt

# Run audio control system
python Test.py
```

### Option 2: Check System Status
```bash
# Run diagnostics and setup check
python setup_check.py
```

## 📋 Features

### ✅ Working Features (No Extra Dependencies)
- **Voice Commands**: Volume control, mute/unmute
- **Speech Recognition**: Google Speech Recognition
- **Text-to-Speech**: System voice feedback
- **Audio Control**: Windows volume control with fallback methods

### 🤖 Optional ML Features (Requires Additional Packages)
- **Face Detection**: Real-time face detection and verification
- **Voice Authentication**: Speaker recognition and verification
- **Model Fine-tuning**: Custom language model training
- **Audio Enhancement**: Noise reduction and processing

## 🎙️ Voice Commands

| Command | Action |
|---------|--------|
| "volume up" | Increase volume by 10% |
| "volume down" | Decrease volume by 10% |
| "volume max" | Set volume to maximum |
| "volume min" | Set volume to minimum |
| "mute" | Mute audio |
| "unmute" | Unmute audio |
| "set volume 50" | Set volume to 50% |
| "exit" / "quit" | Close application |

## 📦 Installation Options

### Minimal Installation (Core Features Only)
```bash
pip install -r requirements_minimal.txt
```

### Full Installation (All Features)
```bash
pip install -r requirements_minimal.txt
pip install -r requirements_ml.txt
```

### Manual Installation
```bash
# Core dependencies
pip install numpy opencv-python cvlib SpeechRecognition pyttsx3 pycaw comtypes

# Optional ML dependencies
pip install torch transformers datasets librosa soundfile scipy speechbrain
```

## 🏃‍♂️ Running the System

### Main Application
```bash
python Test.py
```

### Audio-Only Mode
```bash
python audio_only.py
```

### Individual Components
```bash
# Test audio control
python audio_control_fixed.py

# Test face detection (requires ML dependencies)
python face_auth.py

# Run system diagnostics
python setup_check.py
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Audio Control Not Working
```bash
# Check if pycaw is installed
pip install pycaw comtypes

# Try the fixed audio control
python audio_control_fixed.py
```

#### 2. Speech Recognition Issues
```bash
# Install/update speech recognition
pip install --upgrade SpeechRecognition

# Check microphone permissions
# Windows: Settings > Privacy > Microphone
```

#### 3. Face Detection Not Working
```bash
# Install computer vision dependencies
pip install opencv-python cvlib

# For advanced features
pip install opencv-contrib-python
```

#### 4. Import Errors
```bash
# Update pip
python -m pip install --upgrade pip

# Use virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements_minimal.txt
```

### Error Messages and Solutions

| Error | Solution |
|-------|----------|
| `Import "transformers" could not be resolved` | Optional ML feature - install with `pip install transformers` or ignore |
| `AudioDevice object has no attribute Activate` | Using fallback audio control - functionality still works |
| `Could not understand audio` | Check microphone, speak clearly, ensure internet connection |
| `Camera not found` | Face detection disabled by default - enable in code if needed |

## 📁 Project Structure

```
HackCBS/
├── Test.py                          # Main application
├── audio_control_fixed.py           # Working audio control
├── audio_only.py                    # Audio-only mode
├── face_auth.py                     # Face detection/verification
├── setup_check.py                   # System diagnostics
├── requirements_minimal.txt         # Core dependencies
├── requirements_ml.txt              # ML dependencies
├── enhance_audio_fixed.py           # Audio enhancement
├── voice_auth/
│   └── verify_voice_fixed.py        # Voice authentication
├── data/
│   └── sample_data.json             # Training data
└── finetune_qwen.py                 # Model fine-tuning
```

## 🎯 Usage Examples

### Basic Voice Control
1. Run `python Test.py`
2. Wait for "Voice control activated"
3. Say "volume up" or "volume down"
4. Say "exit" to quit

### Face Detection (Optional)
1. Install ML dependencies: `pip install opencv-contrib-python`
2. Enable face detection in `Test.py`
3. Press 'T' to train your face
4. System will recognize you vs. unknown faces

### Custom Model Training (Advanced)
1. Install ML dependencies: `pip install -r requirements_ml.txt`
2. Prepare training data in `data/sample_data.json`
3. Run `python finetune_qwen.py --data_file data/sample_data.json`

## 🔍 System Requirements

- **Python**: 3.7 or newer
- **OS**: Windows (primary), Linux/Mac (limited testing)
- **RAM**: 4GB minimum, 8GB recommended for ML features
- **Storage**: 2GB free space for ML models
- **Internet**: Required for speech recognition and model downloads

## 🆘 Getting Help

1. **Run Diagnostics**: `python setup_check.py`
2. **Check Dependencies**: Look at requirements files
3. **Start Simple**: Use `audio_only.py` for basic functionality
4. **Check Logs**: Look for error messages in console output

## 📈 Performance Notes

- **Basic audio control**: Lightweight, fast startup
- **Face detection**: Requires camera, moderate CPU usage
- **ML features**: Requires significant RAM and storage
- **Voice recognition**: Requires internet connection

## 🔮 Future Improvements

- [ ] Offline speech recognition
- [ ] Multiple face recognition
- [ ] Custom wake words
- [ ] Web interface
- [ ] Mobile app integration

## 📄 License

This project is for educational purposes. Check individual package licenses for dependencies.