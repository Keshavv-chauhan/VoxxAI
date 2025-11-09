"""
Audio enhancement script using SpeechBrain's MetricGAN+ model.
Processes WAV files for speech enhancement.
"""
import os
from pathlib import Path
import torch
import soundfile as sf
import torchaudio
from transformers import pipeline

def enhance_audio(input_path, output_path=None, sample_rate=16000):
    """
    Enhance audio using MetricGAN+ model.
    
    Args:
        input_path: Path to input WAV file
        output_path: Path to save enhanced audio (optional)
        sample_rate: Target sample rate (default: 16000Hz)
    
    Returns:
        Path to enhanced audio file
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input audio file not found: {input_path}")
        
    # Default output path if none provided
    if output_path is None:
        output_dir = os.path.join(os.path.dirname(input_path), "output")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"enhanced_{os.path.basename(input_path)}")
    
    print(f"Loading audio from {input_path}...")
    
    # Load and resample if needed
    audio, orig_sr = torchaudio.load(input_path)
    if orig_sr != sample_rate:
        resampler = torchaudio.transforms.Resample(orig_sr, sample_rate)
        audio = resampler(audio)
    
    # Convert to mono if stereo
    if audio.shape[0] > 1:
        audio = torch.mean(audio, dim=0, keepdim=True)
    
    print("Loading MetricGAN+ model...")
    enhancer = pipeline("audio-classification", model="speechbrain/metricgan-plus-voicebank")
    
    print("Enhancing audio...")
    enhanced = enhancer(audio.numpy())
    
    print(f"Saving enhanced audio to {output_path}...")
    sf.write(output_path, enhanced, sample_rate)
    
    return output_path

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Enhance speech audio using MetricGAN+")
    parser.add_argument("input", help="Input WAV file path")
    parser.add_argument("--output", help="Output WAV file path (optional)")
    parser.add_argument("--sr", type=int, default=16000, help="Target sample rate (default: 16000)")
    
    args = parser.parse_args()
    
    try:
        enhanced_path = enhance_audio(args.input, args.output, args.sr)
        print(f"\nSuccess! Enhanced audio saved to: {enhanced_path}")
    except Exception as e:
        print(f"Error: {str(e)}")