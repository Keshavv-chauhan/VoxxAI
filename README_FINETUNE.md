# Finetune Qwen (helper)

This repository contains `finetune_qwen.py`, a small helper script to finetune a causal LLM on a JSON/JSONL dataset with fields `prompt` and `response`.

Quick usage (recommended via `accelerate`):

```powershell
# install deps (if not already installed)
python -m pip install -U pip
python -m pip install transformers datasets accelerate bitsandbytes

# run with accelerate for best device handling
accelerate launch finetune_qwen.py --data_file data/your_data.json --model_id Qwen/Qwen2-1.5B-Instruct --output_dir ./my_finetuned_agent --epochs 3
```

Notes:
- The script will attempt to use `device_map="auto"`. If you want 8-bit loading with bitsandbytes, configure `accelerate` and set up an environment that supports it.
- Qwen models on HF may require authentication or special license; ensure you have access and have run `huggingface-cli login` if needed.

Safety:
- The script is conservative and will raise if the `--data_file` is missing. It does not download model weights until you run it.
