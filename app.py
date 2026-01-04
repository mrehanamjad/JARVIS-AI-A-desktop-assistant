import speech_recognition as sr
import webbrowser
import os
import asyncio
import pygame
import edge_tts
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

# ==========================================
# CONFIGURATION: Change the voice here!
# ==========================================
VOICES = [
    # --- MALE VOICES ---
    "en-GB-RyanNeural",        # 0: Classic Jarvis (British Male)
    "en-US-ChristopherNeural", # 1: Deep American (Very serious/Low)
    "en-US-GuyNeural",         # 2: Standard American Male
    "en-AU-WilliamNeural",     # 3: Australian Male
    "en-IE-ConnorNeural",      # 4: Irish Male
    "en-IN-PrabhatNeural",     # 5: Indian Male
    "en-US-EricNeural",        # 6: High Energy American
    "en-GB-ThomasNeural",      # 7: Younger British Male
    "en-US-AndrewNeural",      # 8: Calm American
    "en-US-BrianNeural",       # 9: Professional American
    
    # --- FEMALE VOICES ---
    "en-GB-SoniaNeural",       # 10: Elegant British (Like 'Friday')
    "en-US-JennyNeural",       # 11: Standard American Female
    "en-GB-LibbyNeural",       # 12: Clear British Female
    "en-US-AriaNeural",        # 13: Intelligent American (Sharp)
    "en-AU-NatashaNeural",     # 14: Australian Female
    "en-IE-EmilyNeural",       # 15: Irish Female
    "en-IN-NeerjaNeural",      # 16: Indian Female
    "en-US-EmmaNeural",        # 17: Soft/Kind American
    "en-GB-MaisieNeural",      # 18: Friendly British
    "en-US-MichelleNeural",    # 19: Authoritative American
]

VOICE_INDEX = 1 # <--- CHANGE THIS NUMBER TO SWAP VOICES
SELECTED_VOICE = VOICES[VOICE_INDEX]

# --- AI Brain Setup (Ollama) ---
model = ChatOllama(model="llama3.2:1b") 
store = {}

def get_session_history(session_id: str):
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are JARVIS. You are witty, efficient, and sophisticated. Keep answers short."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

chain = prompt | model
wrapped_chain = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

# --- Enhanced Audio Function ---
async def speak(text):
    print(f"JARVIS: {text}")
    output_file = "jarvis_voice.mp3"
    
    # Generate speech using the selected voice from our array
    communicate = edge_tts.Communicate(text, SELECTED_VOICE)
    await communicate.save(output_file)

    # Initialize and play audio
    pygame.mixer.init()
    pygame.mixer.music.load(output_file)
    pygame.mixer.music.play()
    
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)
    
    pygame.mixer.music.unload()
    try:
        os.remove(output_file)
    except PermissionError:
        pass # Handle cases where file is still being locked

# --- Voice Command Logic ---
def take_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print(f"Listening (Voice: {SELECTED_VOICE})...")
        r.pause_threshold = 0.8
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source)
    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"User: {query}")
        return query.lower()
    except:
        return ""

# --- Main Automation Loop ---
async def main():
    await speak("System online. All neural bridges connected, sir.")

    while True:
        query = take_command()
        if not query:
            continue

        # 1. Open Website Logic
        if 'open youtube' in query:
            await speak("Launching YouTube.")
            webbrowser.open("https://youtube.com")

        elif 'open facebook' in query:
            await speak("Redirecting to Facebook.")
            webbrowser.open("https://facebook.com")

        # 2. Open Any File Logic (Searches your PC)
        elif 'open' in query:
            item = query.replace("open ", "").strip()
            await speak(f"Attempting to launch {item}")
            # This 'start' command works for apps (notepad) or specific paths
            os.system(f"start {item}")

        # 3. Shutdown JARVIS
        elif 'exit' in query or 'go to sleep' in query:
            await speak("Powering down systems. Goodbye, sir.")
            break

        # 4. AI Thinking Logic
        else:
            response = wrapped_chain.invoke(
                {"input": query},
                config={"configurable": {"session_id": "jarvis_session"}}
            )
            await speak(response.content)

if __name__ == "__main__":
    asyncio.run(main())