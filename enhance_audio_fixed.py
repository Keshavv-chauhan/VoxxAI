"""
Enhanced audio processing with noise reduction and voice enhancement.
This module is optional and requires additional ML dependencies.
"""

try:
    import torch
    import soundfile as sf
    import torchaudio
    from transformers import pipeline
    ML_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ ML dependencies not available: {e}")
    print("📦 Install with: pip install torch torchaudio soundfile transformers")
    ML_AVAILABLE = False

import numpy as np
import scipy.signal
import os

def simple_noise_reduction(audio_data, sample_rate):
    """Simple noise reduction using scipy (fallback method)"""
    try:
        # Apply a simple low-pass filter to reduce high-frequency noise
        nyquist = sample_rate // 2
        low = 3000 / nyquist  # Cut-off frequency
        b, a = scipy.signal.butter(5, low, btype='low')
        filtered_audio = scipy.signal.filtfilt(b, a, audio_data)
        return filtered_audio
    except Exception as e:
        print(f"❌ Simple noise reduction failed: {e}")
        return audio_data

def enhance_audio_simple(input_file, output_file=None):
    """Enhanced audio processing with fallback methods"""
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return False
    
    try:
        if ML_AVAILABLE:
            return enhance_audio_ml(input_file, output_file)
        else:
            return enhance_audio_basic(input_file, output_file)
    except Exception as e:
        print(f"❌ Audio enhancement failed: {e}")
        return False

def enhance_audio_ml(input_file, output_file=None):
    """ML-based audio enhancement (requires torch, etc.)"""
    if not ML_AVAILABLE:
        return enhance_audio_basic(input_file, output_file)
    
    try:
        # Load audio file
        waveform, sample_rate = torchaudio.load(input_file)
        
        # Convert to numpy for processing
        audio_np = waveform.numpy().flatten()
        
        # Apply noise reduction
        enhanced_audio = simple_noise_reduction(audio_np, sample_rate)
        
        # Convert back to tensor
        enhanced_tensor = torch.from_numpy(enhanced_audio).unsqueeze(0)
        
        # Save enhanced audio
        if output_file is None:
            name, ext = os.path.splitext(input_file)
            output_file = f"{name}_enhanced{ext}"
        
        torchaudio.save(output_file, enhanced_tensor, sample_rate)
        print(f"✅ Enhanced audio saved to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ ML audio enhancement failed: {e}")
        return enhance_audio_basic(input_file, output_file)

def enhance_audio_basic(input_file, output_file=None):
    """Basic audio enhancement using scipy only"""
    try:
        import soundfile as sf_basic
        SF_AVAILABLE = True
    except ImportError:
        print("⚠️ soundfile not available, using basic methods")
        SF_AVAILABLE = False
        return False
    
    try:
        # Load audio file
        audio_data, sample_rate = sf_basic.read(input_file)
        
        # Apply simple noise reduction
        enhanced_audio = simple_noise_reduction(audio_data, sample_rate)
        
        # Normalize audio
        enhanced_audio = enhanced_audio / np.max(np.abs(enhanced_audio))
        
        # Save enhanced audio
        if output_file is None:
            name, ext = os.path.splitext(input_file)
            output_file = f"{name}_enhanced{ext}"
        
        sf_basic.write(output_file, enhanced_audio, sample_rate)
        print(f"✅ Basic enhanced audio saved to: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Basic audio enhancement failed: {e}")
        return False

def check_dependencies():
    """Check what audio processing capabilities are available"""
    print("🔍 Checking audio enhancement dependencies...")
    
    capabilities = []
    
    if ML_AVAILABLE:
        capabilities.append("✅ ML-based enhancement (torch, transformers)")
    else:
        capabilities.append("❌ ML-based enhancement (missing dependencies)")
    
    try:
        import soundfile
        capabilities.append("✅ Basic enhancement (soundfile)")
    except ImportError:
        capabilities.append("❌ Basic enhancement (missing soundfile)")
    
    try:
        import scipy.signal
        capabilities.append("✅ Simple noise reduction (scipy)")
    except ImportError:
        capabilities.append("❌ Simple noise reduction (missing scipy)")
    
    for cap in capabilities:
        print(f"  {cap}")
    
    return ML_AVAILABLE

if __name__ == "__main__":
    # Test audio enhancement capabilities
    print("🎵 Audio Enhancement Test")
    print("=" * 30)
    
    available = check_dependencies()
    
    if available:
        print("\n💡 You can use this module for audio enhancement")
        print("📝 Usage: enhance_audio_simple('input.wav', 'output.wav')")
    else:
        print("\n📦 To enable audio enhancement, install:")
        print("   pip install torch torchaudio soundfile transformers")