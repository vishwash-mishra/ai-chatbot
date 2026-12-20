"""AI Chatbot - a small learning project in plain Python.

Run it:
    python3 chatbot.py             # uses Gemini if GEMINI_API_KEY is set, otherwise offline
    python3 chatbot.py --offline   # force the rule-based bot (no key, no internet)
    python3 chatbot.py --online    # force Gemini (needs GEMINI_API_KEY)

Chat commands:
    /help    show the commands
    /clear   forget the conversation so far
    /quit    exit
"""

import argparse
import os
import sys

import offline_bot
from gemini_bot import GeminiBot, GeminiError

BANNER = """\
----------------------------------------------
  AI Chatbot
  offline mode: small rule-based bot, no key needed
  online mode : Google Gemini, needs GEMINI_API_KEY
----------------------------------------------
Type /help for commands, /quit to exit.
"""

COMMANDS = """\
/help    show this list
/clear   forget the conversation so far
/quit    exit
Anything else is sent to the bot."""


def pick_bot(force_offline=False, force_online=False):
    """Choose the brain: the rule-based bot or Gemini.

    Returns (bot, mode_name). Falls back to offline mode with a note if the
    online mode was asked for but no key is available.
    """
    has_key = bool(os.environ.get("GEMINI_API_KEY", "").strip())

    if force_offline or not (force_online or has_key):
        return None, "offline"

    try:
        return GeminiBot(), "online (Gemini)"
    except GeminiError as error:
        print("Could not start online mode: {}".format(error))
        print("Continuing in offline mode.\n")
        return None, "offline"


def reply_to(bot, message):
    """Get one reply from whichever brain is active."""
    if bot is None:
        return offline_bot.get_reply(message)
    try:
        return bot.ask(message)
    except GeminiError as error:
        return "Gemini could not answer: {}".format(error)


def main(argv=None):
    parser = argparse.ArgumentParser(description="A small AI chatbot: offline rules, or Google Gemini.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true", help="use the rule-based bot only")
    mode.add_argument("--online", action="store_true", help="use Gemini (needs GEMINI_API_KEY)")
    args = parser.parse_args(argv)

    bot, mode_name = pick_bot(force_offline=args.offline, force_online=args.online)

    print(BANNER)
    print("Mode: {}\n".format(mode_name))

    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            # Ctrl+D or Ctrl+C: leave cleanly instead of printing a traceback.
            print("\nBot: Bye!")
            return 0

        if not message:
            continue

        if message.startswith("/"):
            command = message.lower()
            if command in ("/quit", "/exit", "/q"):
                print("Bot: Bye!")
                return 0
            if command == "/help":
                print(COMMANDS)
                continue
            if command == "/clear":
                if bot is not None:
                    bot.reset()
                print("Bot: Conversation cleared.")
                continue
            print("Bot: I do not know that command. /help shows the ones I have.")
            continue

        print("Bot: {}".format(reply_to(bot, message)))


if __name__ == "__main__":
    sys.exit(main())
