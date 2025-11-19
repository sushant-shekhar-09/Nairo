import speech_recognition as sr
import pyttsx3
import pywhatkit
import pyautogui
import pygetwindow as gw
import time
import datetime
import wikipedia
import pyjokes
import os
import sys
import keyboard
import threading
import tkinter as tk

# ------------------ SPEECH + TTS SETUP ------------------
listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # soft female voice
engine.setProperty('rate', 170)

def talk(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# ------------------ APP OPENING ------------------
def open_app(app_name):
    app_name = app_name.lower()

    paths = {
        "spotify": r"C:\Users\deada\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Spotify.lnk",
        "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
        "powerpoint": r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
        "calculator": "calc.exe",
        "notepad": "notepad.exe",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    }

    if app_name in paths:
        path = paths[app_name]
        try:
            os.startfile(path)
            talk(f"Opening {app_name}")
        except Exception as e:
            talk(f"Couldn't open {app_name}. Error: {e}")
    else:
        talk(f"I couldn't find {app_name} in my known apps list.")

# ------------------ YOUTUBE CONTROL ------------------
def focus_youtube():
    """Focus YouTube or browser window."""
    browser_titles = ["YouTube", "Thorium", "Chrome", "Brave", "Edge", "Opera"]
    for title in browser_titles:
        for window in gw.getWindowsWithTitle(title):
            try:
                window.activate()
                time.sleep(0.5)
                return True
            except:
                continue
    return False

def execute_command(command):
    command = command.lower()
    print(f" Recognized: {command}")

    # --- Play song on YouTube ---
    if 'play' in command and 'youtube' in command:
        song = command.replace('play', '').replace('on youtube', '').strip()
        talk(f"Playing {song} on YouTube")
        pywhatkit.playonyt(song)
        time.sleep(5)
        focus_youtube()

    # --- App opening trigger ---
    elif command.startswith("open "):
        app_name = command.replace("open ", "").strip()
        open_app(app_name)

    # --- Google search ---
    elif command.startswith("search "):
        query = command.replace("search ", "").strip()
        talk(f"Searching for {query}")
        pywhatkit.search(query)

    # --- YouTube playback controls ---
    elif 'pause' in command or 'stop video' in command:
        if focus_youtube():
            pyautogui.press('k')
            talk("Video paused")
        else:
            talk("Could not focus YouTube window")

    elif 'resume' in command or ('play' in command and 'youtube' not in command):
        if focus_youtube():
            pyautogui.press('k')
            talk("Video resumed")
        else:
            talk("Could not focus YouTube window")

    elif 'next' in command:
        if focus_youtube():
            pyautogui.hotkey('shift', 'n')
            talk("Next video")

    elif 'previous' in command or 'back' in command:
        if focus_youtube():
            pyautogui.hotkey('shift', 'p')
            talk("Previous video")

    elif 'full screen' in command:
        if focus_youtube():
            pyautogui.press('f')
            talk("Fullscreen mode")

    elif 'exit full screen' in command:
        if focus_youtube():
            pyautogui.press('esc')
            talk("Exited fullscreen")

    elif 'mute' in command:
        if focus_youtube():
            pyautogui.press('m')
            talk("Muted")

    elif 'unmute' in command:
        if focus_youtube():
            pyautogui.press('m')
            talk("Unmuted")

    elif 'speed up' in command:
        if focus_youtube():
            pyautogui.hotkey('shift', '.')
            talk("Playback speed increased")

    elif 'slow down' in command:
        if focus_youtube():
            pyautogui.hotkey('shift', ',')
            talk("Playback speed decreased")

    elif 'increase' in command:
        if focus_youtube():
            pyautogui.press('up')
            talk("Volume increased")

    elif 'decrease' in command:
        if focus_youtube():
            pyautogui.press('down')
            talk("Volume decreased")

    # --- General features ---
    elif 'time' in command:
        time_now = datetime.datetime.now().strftime('%I:%M %p')
        talk(f"The time is {time_now}")

    elif 'date' in command:
        date_now = datetime.date.today().strftime("%B %d, %Y")
        talk(f"Today's date is {date_now}")

    elif 'who is' in command:
        person = command.replace('who is', '').strip()
        try:
            info = wikipedia.summary(person, 1)
            talk(info)
        except:
            talk("Sorry, I couldn't find information on that.")

    elif 'joke' in command:
        talk(pyjokes.get_joke())

    elif 'stop listening' in command:
        talk("Pausing voice recognition. Say 'start listening' to continue.")
        return "pause"

    elif 'start listening' in command:
        talk("Listening resumed.")
        return "resume"

    elif 'stop' in command or 'goodbye' in command or 'exit' in command:
        talk("Goodbye!")
        sys.exit()

    else:
        talk("Please say that again.")

    return "continue"

# ------------------ LISTENING LOOP ------------------
def take_command():
    paused = False
    while True:
        if paused:
            time.sleep(1)
            continue
        try:
            with sr.Microphone() as source:
                print("🎤 Listening for your command...")
                listener.adjust_for_ambient_noise(source, duration=0.5)
                voice = listener.listen(source, timeout=10, phrase_time_limit=8)
                command = listener.recognize_google(voice)
                state = execute_command(command)
                if state == "pause":
                    paused = True
                elif state == "resume":
                    paused = False
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            talk("Sorry, I didn’t catch that.")
        except sr.RequestError:
            talk("Speech service unavailable.")
        except Exception as e:
            print("Error:", e)

# ------------------ GUI ------------------
def start_assistant():
    threading.Thread(target=take_command, daemon=True).start()
    status_label.config(text="🎤 Nairo is listening...")

root = tk.Tk()
root.title("Nairo Voice Assistant")
root.geometry("400x250")
root.config(bg="#f0f8ff")

title_label = tk.Label(root, text="🎧 Nairo Voice Assistant", font=("Arial", 16, "bold"), bg="#f0f8ff")
title_label.pack(pady=15)

status_label = tk.Label(root, text="Press Start to activate Nairo", font=("Arial", 12), bg="#f0f8ff")
status_label.pack(pady=10)

start_button = tk.Button(root, text="Start Listening", command=start_assistant, font=("Arial", 12), bg="#add8e6", relief="raised", width=15)
start_button.pack(pady=15)

quit_button = tk.Button(root, text="Exit", command=root.destroy, font=("Arial", 12), bg="#ff6f61", relief="raised", width=10)
quit_button.pack(pady=5)

talk("Hello! I am Nairo, how can I assist you?")
root.mainloop()

