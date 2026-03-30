# Modern LLM Chatbot — Part 2: Present AI
# This module loads a small instruction-tuned language model from Hugging Face
# and uses it to generate conversational replies. Unlike ELIZA, the model
# was trained on billions of tokens of text, so it can follow instructions,
# reason across context, and produce coherent multi-sentence answers.

from transformers import pipeline

# ---------------------------------------------------------------------------
# Load the model once at module level so it is not reloaded on every call.
# Qwen2.5-1.5B-Instruct is a compact but capable instruction-tuned model
# that runs on CPU in a reasonable amount of time.
# ---------------------------------------------------------------------------
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

print(f"Loading model: {MODEL_NAME} — this may take a moment on first run...")
text_generator = pipeline(
    "text-generation",
    model=MODEL_NAME
)
print("Model loaded successfully.\n")


def ask_llm(user_message: str) -> str:
    """
    Send a message to the language model and return its response.

    The prompt is formatted so the model knows it is acting as an
    assistant. We strip everything before 'Assistant:' from the output
    so only the model's reply is returned.
    """
    # Simple chat prompt that most instruction-tuned models understand.
    formatted_prompt = f"User: {user_message}\nAssistant:"

    raw_output = text_generator(
        formatted_prompt,
        max_new_tokens=100,
        do_sample=True,        # Enable sampling for varied responses
        temperature=0.7        # Moderate randomness — not too stiff, not too wild
    )

    # Extract only the assistant's portion of the generated text.
    full_text = raw_output[0]["generated_text"]
    assistant_reply = full_text.split("Assistant:")[-1].strip()

    return assistant_reply


# ---------------------------------------------------------------------------
# Interactive loop — runs when the file is executed directly.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 50)
    print("  Modern LLM Chatbot — Instruction-Tuned AI")
    print("=" * 50)
    print("Ask me anything. Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Bot: Goodbye! It was nice chatting with you.")
            break

        response = ask_llm(user_input)
        print(f"Bot: {response}\n")
