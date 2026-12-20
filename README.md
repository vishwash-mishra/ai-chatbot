# AI Chatbot

A small chatbot in plain Python that I built to learn how a chat program fits together: a loop that reads input, a place where replies come from, and a little bit of state that remembers the conversation.

It runs in a terminal, and there is a small web page too. It has two modes:

- **Offline mode** needs no API key and no internet. A small rule-based bot answers greetings, tells the time and date, does simple arithmetic, tells a joke, and shares a study tip.
- **Online mode** uses Google's Gemini API (free tier) when the `GEMINI_API_KEY` environment variable is set. Replies then come from a real language model, and the bot remembers the conversation.

This is a learning project, not a product. It is deliberately small so that every line can be read and understood.

## What it can do

Offline mode understands a handful of intents:

| You type | It answers |
| --- | --- |
| `hello`, `hi`, `hey` | a greeting |
| `what time is it` / `what is the date` | the local time or date |
| `12 * 7`, `45 / 9`, `2 + 3 * 4` | the result, using a safe calculator |
| `tell me a joke` | one of a few programming jokes |
| `give me a study tip` | one of a few study tips |
| `help` | a short description of what it can do |

Anything else gets an honest "I do not know that one yet" with a suggestion of what to try.

Online mode answers anything Gemini can answer, with the conversation so far sent along with each message.

## Requirements

Python 3.8 or newer. Nothing else: there are no packages to install, because both modes use only the standard library.

## Run it

```bash
git clone https://github.com/vishwash-mishra/ai-chatbot.git
cd ai-chatbot
python3 chatbot.py --offline
```

That starts the terminal chat. Commands inside the chat:

```
/help    show the commands
/clear   forget the conversation so far
/quit    exit
```

Without any flag, `python3 chatbot.py` uses Gemini if `GEMINI_API_KEY` is set and falls back to offline mode if it is not.

## Online mode with a free Gemini key

1. Open <https://aistudio.google.com/> and sign in with a Google account.
2. Click **Get API key**, then **Create API key**. The free tier needs no credit card.
3. Copy the key and set it as an environment variable (do not put it in the code):

   Linux or macOS:
   ```bash
   export GEMINI_API_KEY="your-key-here"
   ```

   Windows PowerShell:
   ```powershell
   $env:GEMINI_API_KEY = "your-key-here"
   ```

4. Start the bot:

   ```bash
   python3 chatbot.py --online
   ```

The key is only ever read from the environment. `.env` is listed in `.gitignore`, so a key kept in that file never reaches GitHub. There is a `.env.example` showing the variable name.

The default model is `gemini-3.5-flash`. Model names change over time, so if you see a "model not found" error, set another one:

```bash
export GEMINI_MODEL="gemini-3.5-flash-lite"
```

Two honest notes about the free tier: the limits are per Google Cloud project and are shown in AI Studio rather than fixed in the docs, and Google says free tier prompts may be used to improve its products. Do not send anything private through a free key.

## Web page

```bash
python3 web_ui.py
```

Then open <http://localhost:8000>. It is the same bot behind a small page, with the same offline and online modes. It has no login and keeps a single conversation in memory, so it is for your own computer only, not for the internet.

![Chatbot web page](screenshot.png)

## Example session

Real output from `python3 chatbot.py --offline`. Greetings and jokes are picked at random, so yours will differ.

```
----------------------------------------------
  AI Chatbot
  offline mode: small rule-based bot, no key needed
  online mode : Google Gemini, needs GEMINI_API_KEY
----------------------------------------------
Type /help for commands, /quit to exit.

Mode: offline

You: hello
Bot: Hello! I am a small chatbot running on your own computer. Ask me for the time, a joke, or some math.
You: what is 12 * 7
Bot: That comes to 84.
You: what time is it
Bot: It is 12:17 PM on your computer.
You: tell me a joke
Bot: I would tell you a UDP joke, but you might not get it.
You: how do rockets work
Bot: I do not know that one yet. Offline mode only understands a few things: try 'hello', 'what time is it', 'tell me a joke', or '12 * 7'. Set a GEMINI_API_KEY and start with --online to talk to a real model.
You: /quit
Bot: Bye!
```

## Files

```
chatbot.py           the terminal chat loop, mode selection and chat commands
offline_bot.py       the rule-based bot: intent matching and the safe calculator
gemini_bot.py        the Gemini REST call, conversation history and error messages
web_ui.py            a small web page for the same bot, using http.server
test_offline_bot.py  unit tests for the offline bot
requirements.txt     notes that there is nothing to install
.env.example         the environment variable to copy into your own .env
screenshot.png       the web page
```

## How it works

**Offline mode** lowercases the message and looks for keywords. Math is tried first: the message is parsed with Python's `ast` module and only numbers and `+ - * / // % **` are allowed, so a message can never run real code. Everything else falls through a short list of intents and ends at a fallback reply.

**Online mode** builds a `contents` list of `user` and `model` turns, posts it to `https://generativelanguage.googleapis.com/v1beta/models/<model>:generateContent` with `urllib`, and reads the reply from `candidates[0].content.parts[0].text`. HTTP errors are turned into readable messages instead of tracebacks.

## Tests

```bash
python3 -m unittest -v
```

The tests cover the calculator (including divide by zero, huge powers, and a check that code is not executed), the intent matching, and the fallback reply.

## What it does not do

- Offline mode is keyword matching. It is not machine learning and it will not understand a sentence it has no rule for.
- There is no streaming, no file or image input, and no saved history: close the program and the conversation is gone.
- The web page has no login and serves one conversation, so it is local only.
- Only the Gemini provider is supported.

## License

MIT, see [LICENSE](LICENSE).
