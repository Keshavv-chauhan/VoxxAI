from transformers import pipeline

# Load the locally saved model from the default output directory
model_path = "./my_finetuned_agent"  # This is the default save path from finetune_qwen.py
try:
    # Create a text generation pipeline with the local model
    ai = pipeline(
        "text-generation",
        model=model_path,
        device_map="auto"  # Will use GPU if available
    )
    
    # Test some example prompts
    test_prompts = [
        "Open VS Code",
        "Create folder test",
        "Explain what a neural network is",
        # Try a new prompt to test generalization
        "List files in current directory"
    ]
    
    print("Testing the model with some prompts:\n")
    for prompt in test_prompts:
        print(f"Prompt: {prompt}")
        result = ai(prompt, max_length=100, num_return_sequences=1)
        print(f"Response: {result[0]['generated_text']}\n")

except ImportError as e:
    print(f"❌ Missing required dependencies: {e}")
    print("📦 Install with: pip install transformers torch")
except FileNotFoundError as e:
    print(f"❌ Model not found: {e}")
    print("📝 Train the model first using: python finetune_qwen.py")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("💡 Check if the model path exists and dependencies are installed")