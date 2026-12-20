"""A tiny web chat page for the same bot. Standard library only.

Run:
    python3 web_ui.py
then open http://localhost:8000 in your browser.

This is meant for your own computer. It has no login and keeps one
conversation in memory, so do not put it on the public internet.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import offline_bot
from chatbot import reply_to, pick_bot

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8000"))

# One bot for the whole page. Fine for a local learning project.
BOT, MODE = pick_bot()

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Chatbot</title>
<style>
  body { font-family: system-ui, sans-serif; background: #f4f4f6; margin: 0; }
  main { max-width: 640px; margin: 40px auto; background: #fff; border-radius: 12px;
         box-shadow: 0 2px 12px rgba(0,0,0,.08); overflow: hidden; }
  header { padding: 16px 20px; border-bottom: 1px solid #eee; }
  header h1 { margin: 0; font-size: 18px; }
  header p { margin: 4px 0 0; font-size: 13px; color: #666; }
  #chat { height: 420px; overflow-y: auto; padding: 16px 20px; }
  .msg { margin: 0 0 12px; display: flex; }
  .msg span { padding: 9px 13px; border-radius: 14px; max-width: 80%; line-height: 1.4;
              white-space: pre-wrap; font-size: 15px; }
  .you { justify-content: flex-end; }
  .you span { background: #2f6fed; color: #fff; }
  .bot span { background: #eef0f4; color: #111; }
  form { display: flex; gap: 8px; padding: 12px 16px; border-top: 1px solid #eee; }
  input { flex: 1; padding: 11px 13px; border: 1px solid #ddd; border-radius: 8px; font-size: 15px; }
  button { padding: 11px 18px; border: 0; border-radius: 8px; background: #2f6fed; color: #fff;
           font-size: 15px; cursor: pointer; }
  button:disabled { background: #9db4e8; cursor: default; }
</style>
</head>
<body>
<main>
  <header>
    <h1>AI Chatbot</h1>
    <p id="mode">mode: __MODE__</p>
  </header>
  <div id="chat">
    <p class="msg bot"><span>Hi! I am a small chatbot project. Try "hello", "what time is it" or "12 * 7".</span></p>
  </div>
  <form id="form">
    <input id="text" autocomplete="off" placeholder="Type a message" autofocus>
    <button id="send" type="submit">Send</button>
  </form>
</main>
<script>
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('text');
const send = document.getElementById('send');

function add(text, who) {
  const p = document.createElement('p');
  p.className = 'msg ' + who;
  const span = document.createElement('span');
  span.textContent = text;
  p.appendChild(span);
  chat.appendChild(p);
  chat.scrollTop = chat.scrollHeight;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  add(message, 'you');
  input.value = '';
  input.disabled = true;
  send.disabled = true;
  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: message})
    });
    const data = await response.json();
    add(data.reply, 'bot');
  } catch (error) {
    add('Could not reach the server. Is web_ui.py still running?', 'bot');
  } finally {
    input.disabled = false;
    send.disabled = false;
    input.focus();
  }
});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        page = PAGE.replace("__MODE__", MODE).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            message = str(payload.get("message", "")).strip()
        except (ValueError, AttributeError):
            message = ""

        if not message:
            body = json.dumps({"reply": "Please send a message."}).encode("utf-8")
        else:
            body = json.dumps({"reply": reply_to(BOT, message)}).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    print("Chatbot web UI on http://{}:{}/  (mode: {})".format(HOST, PORT, MODE))
    print("Press Ctrl+C to stop.")
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
