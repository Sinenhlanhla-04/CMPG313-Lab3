# ELIZA-style Chatbot — Part 1: Past AI
# This module implements a simple rule-based chatbot inspired by the original
# ELIZA program developed at MIT in the 1960s. It uses NLTK's built-in ELIZA
# rules as a baseline, then demonstrates how those rules can be customised.

from nltk.chat.eliza import eliza_chatbot


def ask_eliza(message: str) -> str:
    """
    Pass a user message to the ELIZA chatbot and return its reply.

    ELIZA works by scanning the input for keywords and applying
    pre-written transformation rules — there is no understanding,
    only pattern matching.
    """
    reply = eliza_chatbot.respond(message)
    return reply


# -----------------------------------------------------------------------
# Run the chatbot interactively when this file is executed directly.
# -----------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 50)
    print("  ELIZA — Rule-Based Chatbot (1960s style AI)")
    print("=" * 50)
    print("Say hello, share how you feel, or describe a problem.")
    print("Enter 'quit' at any time to exit.\n")

    # Use NLTK's built-in conversation loop, which handles the
    # input/output cycle and the quit command for us.
    eliza_chatbot.converse()
