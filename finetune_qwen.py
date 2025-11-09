"""Simple finetune script for a causal LLM (safe defaults).

Usage (recommended with `accelerate launch`):
    accelerate launch finetune_qwen.py --data_file data/your_data.json --model_id Qwen/Qwen2-1.5B-Instruct

This script is intentionally conservative: it builds a Trainer-friendly dataset pipeline and
documents how to run it. It does not automatically kick off training when imported so tests
can import it without downloading large weights.
"""
import argparse
import os

try:
    from datasets import load_dataset
    from transformers import (
        AutoTokenizer,
        AutoModelForCausalLM,
        TrainingArguments,
        Trainer,
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError as e:
    print(f"❌ Missing ML dependencies: {e}")
    print("📦 Install with: pip install transformers datasets accelerate torch")
    TRANSFORMERS_AVAILABLE = False


def get_args():
    parser = argparse.ArgumentParser(description="Finetune a causal LLM on (prompt,response) JSON lines")
    parser.add_argument("--data_file", type=str, required=True, help="Path to JSON or JSONL file with fields 'prompt' and 'response'")
    parser.add_argument("--model_id", type=str, default="Qwen/Qwen2-1.5B-Instruct", help="Hugging Face model id")
    parser.add_argument("--output_dir", type=str, default="./my_finetuned_agent", help="Where to save the finetuned model")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--per_device_train_batch_size", type=int, default=2)
    parser.add_argument("--gradient_accumulation_steps", type=int, default=4)
    parser.add_argument("--fp16", action="store_true", help="Use fp16 if supported")
    return parser.parse_args()


def build_tokenizer_and_model(model_id, use_8bit=False, trust_remote_code=False):
    """Load tokenizer and model with safe fallbacks.

    Arguments:
        model_id: HF id
        use_8bit: try load_in_8bit if bitsandbytes available
        trust_remote_code: if the model requires remote code
    Returns:
        tokenizer, model
    """
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=trust_remote_code)

    # Try efficient loading when available; fall back to full precision CPU/GPU.
    try:
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            device_map="auto",
            load_in_8bit=use_8bit,
            trust_remote_code=trust_remote_code,
        )
    except TypeError:
        # older transformers/peft combinations may not accept load_in_8bit/device_map
        model = AutoModelForCausalLM.from_pretrained(model_id, trust_remote_code=trust_remote_code)

    return tokenizer, model


def tokenize_function(examples, tokenizer):
    # For instruction-style data: inputs are prompts, labels are responses.
    # Use tokenizer(..., text_target=...) for newer tokenizers that support it (seq2seq-style).
    # For causal LM training with the Trainer, we will concatenate prompt + response and use labels.
    prompts = examples.get("prompt")
    responses = examples.get("response")
    encodings = tokenizer(prompts, truncation=True)
    target_encodings = tokenizer(responses, truncation=True)

    # Simple concatenation to produce model inputs and labels.
    input_ids = []
    attention_mask = []
    labels = []

    for inp, tgt, inp_att, tgt_att in zip(encodings["input_ids"], target_encodings["input_ids"], encodings.get("attention_mask", []), target_encodings.get("attention_mask", [])):
        # concatenate and set labels to full sequence (Trainer will shift as needed)
        seq = inp + tgt
        mask = []
        if inp_att and tgt_att:
            mask = inp_att + tgt_att
        input_ids.append(seq)
        attention_mask.append(mask)
        labels.append(seq.copy())

    return {"input_ids": input_ids, "attention_mask": attention_mask, "labels": labels}


def main():
    args = get_args()

    # load dataset
    if not os.path.exists(args.data_file):
        raise FileNotFoundError(f"Data file not found: {args.data_file}")

    dataset = load_dataset("json", data_files=args.data_file)

    # build tokenizer/model (do NOT force 8bit here; let user set up accelerate/bitsandbytes)
    tokenizer, model = build_tokenizer_and_model(args.model_id)

    # Tokenize - using map with batched=True
    tokenized = dataset.map(lambda ex: tokenize_function(ex, tokenizer), batched=True, remove_columns=dataset["train"].column_names)

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.per_device_train_batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        fp16=args.fp16,
        save_total_limit=2,
        logging_dir="./logs",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
    )

    trainer.train()

    model.save_pretrained(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)


if __name__ == "__main__":
    if not TRANSFORMERS_AVAILABLE:
        print("\n❌ Cannot run finetuning - missing dependencies!")
        print("📦 Install required packages:")
        print("   pip install transformers datasets accelerate torch")
        print("   pip install bitsandbytes  # Optional for 8-bit training")
        exit(1)
    
    main()
