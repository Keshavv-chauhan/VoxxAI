import scipy
import torch
from transformers import AutoTokenizer, VitsModel


def text_to_audio(text, output_audio_path):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = VitsModel.from_pretrained("facebook/mms-tts-hin").to(device)
    tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-hin")

    inputs = tokenizer(text, return_tensors="pt")

    with torch.no_grad():
        output = model(**inputs).waveform

    scipy.io.wavfile.write(
        output_audio_path,
        rate=model.config.sampling_rate,
        data=output.float().numpy().T,
    )
