# changes are make the listening.. more time and make the could not underadand command time less after speaking that sentence it should run listening
# To execute this 4th code in terminal >> py -3.11 main.py
import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from groq import Groq
from gtts import gTTS
import pygame
import os
import time
import re

# ----------------- CONFIG -----------------
newsapi = "NEWS_API_KEY"
GROQ_API_KEY = "GROQ_API_KEY"

recognizer = sr.Recognizer()
engine = pyttsx3.init()

# ----------------- SPEAK -----------------
def speak(text):
    tts = gTTS(text=text, lang="en")
    tts.save("temp.mp3")
    pygame.mixer.init()
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()
    os.remove("temp.mp3")

# ----------------- AI PROCESS -----------------
def aiProcess(command):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    try:
        # Ignore clearly misheard phrases (contain only Hindi/other noise)
        if re.search(r'[^\x00-\x7F]+', command):
            return "Sorry, I could not understand that."
        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "system", "content": "You are Jarvis, a helpful AI assistant. Give short answers."},
                {"role": "user", "content": command}
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"AI Error: {e}")
        return "Sorry, I cannot answer that right now."

# ----------------- COMMANDS -----------------
def processCommand(c):
    c = c.lower()

    if "open google" in c:
        webbrowser.open("https://google.com")
    elif "open youtube" in c:
        webbrowser.open("https://youtube.com")
    elif "open facebook" in c:
        webbrowser.open("https://facebook.com")
    elif "open linkedin" in c:
        webbrowser.open("https://linkedin.com")
    elif c.startswith("play "):
        song = c.replace("play ", "")
        if song in musicLibrary.music:
            webbrowser.open(musicLibrary.music[song])
        else:
            speak("Song not found")
    elif "news" in c:
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            data = r.json()
            articles = data.get("articles", [])
            for article in articles[:5]:
                speak(article["title"])
        else:
            speak("Sorry, I cannot fetch news now")
    elif "exit" in c or "stop" in c:
        speak("Exiting Jarvis. Goodbye!")
        exit(0)
    elif "sleep" in c:
        speak("Going to sleep. Say 'Jarvis' to wake me up again.")
        return "sleep"
    else:
        output = aiProcess(c)
        speak(output)

# ----------------- LISTEN HELPER -----------------
def listen_command(timeout=15, phrase_time_limit=20):
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("Listening...")
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        return recognizer.recognize_google(audio)

# ----------------- MAIN -----------------
def main():
    speak("Initializing Jarvis... Waiting for wake word.")
    print("Waiting for wake word...")

    while True:
        try:
            word = listen_command(timeout=120, phrase_time_limit=20)
            if "jarvis" in word.lower():
                # Check if "sleep" command is combined with "jarvis"
                if "sleep" in word.lower():
                    speak("Going to sleep. Say 'Jarvis' to wake me up again.")
                    print("Going to sleep...")
                    continue
                
                speak("Yes? Jarvis Activated!")
                print("Yes?")
                print("Jarvis Activated!")

                while True:
                    try:
                        command = listen_command(timeout=120, phrase_time_limit=20)
                        print(f"You said: {command}")
                        result = processCommand(command)
                        if result == "wait":
                            print("Waiting for wake word...")
                            break
                    except sr.UnknownValueError:
                        print("Could not understand command, please repeat.")
                        speak("Could not understand command, please repeat.")
                    except sr.RequestError as e:
                        print(f"Recognition error: {e}")

        except sr.UnknownValueError:
            continue
        except sr.RequestError as e:
            print(f"Error with recognition service: {e}")
            time.sleep(1)
        except KeyboardInterrupt:
            print("Exiting Jarvis...")
            speak("Goodbye!")
            break

if __name__ == "__main__":
    main()