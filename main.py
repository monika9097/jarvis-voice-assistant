import speech_recognition as sr
import webbrowser
import requests
import os
import musicLibrary

from dotenv import load_dotenv
from google import genai
from gtts import gTTS
import pygame

# -----------------------------
# Configuration
# -----------------------------

load_dotenv()

newsapi = os.getenv("NEWS_API_KEY")

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

r = sr.Recognizer()
r.energy_threshold = 300
r.dynamic_energy_threshold = True

# -----------------------------
# Speak Function
# -----------------------------

def speak(text):
    print(f"Jarvis: {text}")

    tts = gTTS(text)
    tts.save("temp.mp3")

    pygame.mixer.init()
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()

    if os.path.exists("temp.mp3"):
        os.remove("temp.mp3")


# -----------------------------
# Gemini AI
# -----------------------------

def aiProcess(command):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            You are Jarvis, a virtual assistant like Alexa.
            Give short and helpful responses.

            User: {command}
            """
        )

        return response.text

    except Exception as e:
        print("Gemini Error:", e)
        return "Sorry, I am unable to process that request."


# -----------------------------
# Command Processor
# -----------------------------

def processCommand(c):

    c = c.lower()

    # Websites

    if "open google" in c:
        speak("Opening Google")
        webbrowser.open_new_tab("https://google.com")

    elif "open facebook" in c:
        speak("Opening Facebook")
        webbrowser.open_new_tab("https://facebook.com")

    elif "open youtube" in c:
        speak("Opening YouTube")
        webbrowser.open_new_tab("https://youtube.com")

    elif "open linkedin" in c:
        speak("Opening LinkedIn")
        webbrowser.open_new_tab("https://linkedin.com")

    # Music

    elif c.startswith("play"):

        song = c.replace("play", "").strip()

        print(f"Song extracted: '{song}'")
        print("Available songs:", list(musicLibrary.music.keys()))

        found = False

        for key, url in musicLibrary.music.items():

            if key.lower() in song or song in key.lower():

                speak(f"Playing {key}")
                webbrowser.open_new_tab(url)

                found = True
                break

        if not found:
            speak("Song not found")

    # News

    elif "news" in c:

        speak("Fetching latest news")

        try:

            response = requests.get(
            f"https://newsapi.org/v2/top-headlines?country=us&apiKey={newsapi}"
            )

            print("Status Code:", response.status_code)

            data = response.json()

            print(data)

            if response.status_code == 200:

                articles = data.get("articles", [])

                print(f"Found {len(articles)} articles")

                if not articles:
                    speak("No news articles found")
                    return

                for article in articles[:5]:
                    print(article["title"])
                    speak(article["title"])

            else:
                speak("Unable to fetch news")

        except Exception as e:
            print("News Error:", e)
            speak("Error while fetching news")

    # AI

    else:

        output = aiProcess(c)
        speak(output)


# -----------------------------
# Main Program
# -----------------------------

if __name__ == "__main__":

    speak("Initializing Jarvis")

    while True:

        try:

            with sr.Microphone() as source:

                print("\nAdjusting for noise...")
                r.adjust_for_ambient_noise(source, duration=1)

                print("Listening...")

                audio = r.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=5
                )

            command = r.recognize_google(audio)

            print("=" * 60)
            print("Google heard:", command)
            print("=" * 60)

            command = command.lower()

            if "jarvis" in command:

                command = command.replace("jarvis", "").strip()

                print(f"Executing: {command}")

                processCommand(command)

        except sr.UnknownValueError:
            print("Could not understand audio")

        except sr.WaitTimeoutError:
            print("Listening timeout")

        except Exception as e:
            print("Error:", e)
