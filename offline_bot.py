"""A tiny rule-based chatbot. No API key, no internet, no dependencies.

How it works: it looks for keywords in what the user typed and picks a reply.
This is not machine learning. It is simple pattern matching, which makes it a
good first project: you can read every line and see exactly why a reply came
out. The online mode (gemini_bot.py) replaces this with a real language model.
"""

import ast
import operator
import random
import re
from datetime import datetime

# Words that mean "hello". If the message contains any of these, we greet back.
GREETING_WORDS = ("hi", "hello", "hey", "namaste", "hola", "yo")

JOKES = [
    "Why did the programmer quit his job? Because he didn't get arrays.",
    "I would tell you a UDP joke, but you might not get it.",
    "There are 10 kinds of people: those who understand binary and those who don't.",
    "A SQL query walks into a bar, walks up to two tables and asks: can I join you?",
]

STUDY_TIPS = [
    "Pick one topic and stay on it for 25 minutes, then take a 5 minute break.",
    "Solve the same problem twice: once to get it working, once to understand why it worked.",
    "Write down what confused you today. Tomorrow, start with that.",
    "Explain the idea out loud to a friend. If you get stuck, that is the part to study.",
]

# A whitelist of the only math operations the calculator will run.
# Anything not on this list is refused, so a message can never run real code.
MATH_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def _eval_node(node):
    """Walk a parsed math expression and return its value."""
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in MATH_OPERATORS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        # Keep powers small so a message like 9**9**9 cannot freeze the program.
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("that number is too big for me")
        return MATH_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _eval_node(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError("I can only do + - * / // % **")


def calculate(text):
    """Try to read the message as arithmetic. Return a reply, or None if it is not math."""
    cleaned = text.lower()
    for word in ("what is", "whats", "calculate", "how much is", "="):
        cleaned = cleaned.replace(word, " ")
    cleaned = cleaned.replace("x", "*").replace("times", "*").replace("divided by", "/")
    cleaned = cleaned.strip()

    # It is only math if it has a digit and nothing except digits, operators and brackets.
    if not any(ch.isdigit() for ch in cleaned):
        return None
    if not re.fullmatch(r"[0-9+\-*/%(). ]+", cleaned):
        return None

    try:
        value = _eval_node(ast.parse(cleaned, mode="eval"))
    except ZeroDivisionError:
        return "You cannot divide by zero, not even for me."
    except Exception:
        return None

    if isinstance(value, float):
        # 7.0 reads better as 7, but 3.5 stays 3.5.
        value = round(value, 10)
        if value == int(value):
            value = int(value)
    return "That comes to {}.".format(value)


def get_reply(message):
    """Return a reply for one message. This is the whole 'brain' of offline mode."""
    text = message.lower().strip()

    if not text:
        return "I did not catch that. Try typing a few words."

    # 1. Math first, so "what is 12 * 7" is answered as arithmetic.
    math_reply = calculate(message)
    if math_reply:
        return math_reply

    # 2. Keyword matching. The first group that matches wins.
    if any(word in text.split() for word in GREETING_WORDS):
        return random.choice([
            "Hello! I am a small chatbot running on your own computer. Ask me for the time, a joke, or some math.",
            "Hi there. What would you like to talk about?",
            "Hey! Nice to meet you. Type /help to see what I can do.",
        ])

    if "how are you" in text or "how do you feel" in text:
        return "I am a short Python script, so I am always fine. How are you?"

    if "your name" in text or "who are you" in text or "what are you" in text:
        return ("I am a beginner-friendly chatbot project. "
                "Offline I use simple keyword rules. With a Gemini API key I can use a real language model.")

    if "time" in text and ("what" in text or "current" in text or "now" in text):
        return "It is {} on your computer.".format(datetime.now().strftime("%I:%M %p").lstrip("0"))

    if "date" in text or "day is it" in text or "today" in text:
        return "Today is {}.".format(datetime.now().strftime("%A, %d %B %Y"))

    if "joke" in text:
        return random.choice(JOKES)

    if "study" in text or "focus" in text or "learn" in text:
        return random.choice(STUDY_TIPS)

    if "help" in text or "what can you do" in text:
        return ("I can tell you the time or date, do simple math (try: 12 * 7), "
                "tell a joke, or share a study tip. Type /help for the chat commands.")

    if "thank" in text:
        return "You are welcome."

    if "bye" in text or "goodbye" in text or "see you" in text:
        return "Bye! Type /quit to close the program."

    if "who made you" in text or "who built you" in text:
        return "I was built as a learning project in Python."

    # 3. Nothing matched. Be honest and suggest something that works.
    return ("I do not know that one yet. Offline mode only understands a few things: "
            "try 'hello', 'what time is it', 'tell me a joke', or '12 * 7'. "
            "Set a GEMINI_API_KEY and start with --online to talk to a real model.")
