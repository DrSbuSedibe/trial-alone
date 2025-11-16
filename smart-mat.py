"""
Smart Mat — Talking personal assistant
Developed by: Dr Sibusiso Sedibe

Features:
- Voice input (microphone) with text fallback
- Text-to-speech replies
- Commands: greetings, time, date, open websites, web search, wikipedia lookup, jokes, simple math
- Easily extendable (add new command handlers)
"""

import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import wikipedia
import random
import ast
import operator
import sys

# ---------- Configuration ----------
ASSISTANT_NAME = "Smart Mat"
DEVELOPER = "Dr Sibusiso Sedibe"
VOICE_RATE = 160
VOICE_VOLUME = 0.9
WIKIPEDIA_LANG = "en"
# -----------------------------------

# Initialize TTS engine
engine = pyttsx3.init()
engine.setProperty("rate", VOICE_RATE)
engine.setProperty("volume", VOICE_VOLUME)
# Optionally choose a voice (male/female) — default picks first available.
voices = engine.getProperty("voices")
if voices:
    engine.setProperty("voice", voices[0].id)  # change index for different voice

def speak(text: str):
    """Speak the given text and also print it."""
    print(f"{ASSISTANT_NAME}: {text}")
    engine.say(text)
    engine.runAndWait()

# Recognizer for speech input
recognizer = sr.Recognizer()

def listen(timeout=5, phrase_time_limit=8):
    """Attempt to listen via microphone. Fall back to text input if microphone not available or recognition fails."""
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening... (you may speak now)")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            command = recognizer.recognize_google(audio)
            print(f"You: {command}")
            return command.lower()
    except sr.WaitTimeoutError:
        print("No voice detected (timeout).")
    except sr.UnknownValueError:
        print("Sorry — I couldn't understand the audio.")
    except sr.RequestError:
        print("Speech recognition service unavailable.")
    except Exception as e:
        print("Microphone/Recognition error:", e)

    # Fallback to typed input
    typed = input("Type your command: ")
    return typed.lower()

# Safe math evaluator using AST (only basic operators)
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
}

def safe_eval(expr: str):
    """Evaluate simple math expression safely using AST."""
    try:
        node = ast.parse(expr, mode='eval')
        return _eval_node(node.body)
    except Exception as e:
        raise ValueError("Invalid expression") from e

def _eval_node(node):
    if isinstance(node, ast.Num):  # <number>
        return node.n
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            return ALLOWED_OPERATORS[op_type](left, right)
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            operand = _eval_node(node.operand)
            return ALLOWED_OPERATORS[op_type](operand)
    raise ValueError("Unsupported expression")

# Command handlers
def handle_greeting():
    now = datetime.datetime.now()
    greet = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
    speak(f"{greet}, I'm {ASSISTANT_NAME}, your personal assistant developed by {DEVELOPER}. How can I help you?")

def handle_time():
    now = datetime.datetime.now().strftime("%H:%M")
    speak(f"The time is {now}.")

def handle_date():
    today = datetime.datetime.now().strftime("%A, %B %d, %Y")
    speak(f"Today's date is {today}.")

def handle_open_website(site_name: str):
    # common shortcuts
    site_map = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "github": "https://github.com",
        "gmail": "https://mail.google.com",
    }
    url = site_map.get(site_name, "")
    if not url:
        # try to open as given (simple heuristic)
        if "." not in site_name:
            url = "https://www." + site_name + ".com"
        else:
            url = "https://" + site_name
    speak(f"Opening {site_name}")
    webbrowser.open(url)

def handle_search_web(query: str):
    speak(f"Searching the web for {query}")
    url = f"https://www.google.com/search?q={webbrowser.quote(query)}"
    webbrowser.open(url)

def handle_wikipedia(query: str):
    try:
        wikipedia.set_lang(WIKIPEDIA_LANG)
        summary = wikipedia.summary(query, sentences=2)
        speak(summary)
    except wikipedia.DisambiguationError as e:
        speak("There are multiple results for that topic. Try being more specific.")
    except Exception:
        speak("I couldn't find that on Wikipedia.")

def handle_joke():
    jokes = [
        "Why did the programmer quit his job? Because he didn't get arrays.",
        "Why do robots always get the job? They have all the right algorithms.",
        "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.'"
    ]
    speak(random.choice(jokes))

def handle_calculate(expression: str):
    try:
        result = safe_eval(expression)
        speak(f"The result is {result}")
    except Exception:
        speak("I couldn't calculate that. Please use a simple math expression like 2+3*4.")

# Main loop
def main():
    speak(f"Hello — I am {ASSISTANT_NAME}. Say 'help' to hear what I can do.")
    while True:
        command = listen()
        if not command:
            continue

        # Quit
        if any(kw in command for kw in ["exit", "quit", "goodbye", "shut down", "stop"]):
            speak("Goodbye! If you need me again, just call me.")
            break

        elif any(kw in command for kw in ["hello", "hi", "hey", "good morning", "good evening"]):
            handle_greeting()

        elif "time" in command:
            handle_time()

        elif "date" in command:
            handle_date()

        elif command.startswith("open "):
            # e.g., "open youtube"
            site = command.replace("open ", "", 1).strip()
            handle_open_website(site)

        elif command.startswith("search for ") or command.startswith("search "):
            q = command.replace("search for ", "", 1).replace("search ", "", 1).strip()
            handle_search_web(q)

        elif command.startswith("wiki ") or command.startswith("wikipedia ") or "wikipedia" in command:
            q = command.replace("wikipedia", "").replace("wiki", "").strip()
            if not q:
                q = input("What should I look up on Wikipedia? ")
            handle_wikipedia(q)

        elif "joke" in command:
            handle_joke()

        elif command.startswith("calculate ") or command.startswith("what is "):
            expr = command.replace("calculate ", "", 1).replace("what is ", "", 1).strip()
            # remove words like 'equals'
            expr = expr.replace("equals", "=").replace("is", "")
            # replace spoken words optionally
            expr = expr.replace("times", "*").replace("x", "*").replace("minus", "-").replace("plus", "+")
            handle_calculate(expr)

        elif "help" in command:
            speak("I can tell the time, date, open websites, search the web, look things up on Wikipedia, tell a joke, and do simple calculations. Try commands like: 'time', 'open youtube', 'search for python tutorials', 'wikipedia python', 'calculate 2 + 2'.")
        else:
            # fallback: try a short web search
            speak("I didn't understand that exactly. Should I search the web for it? (yes/no)")
            ans = listen(timeout=3, phrase_time_limit=3)
            if ans and ("yes" in ans or "yeah" in ans or "y" == ans.strip()):
                handle_search_web(command)
            else:
                speak("Alright — let me know something else.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        speak("Shutting down. Goodbye.")
        sys.exit(0)
