import streamlit as st
import random
import pyttsx3
import speech_recognition as sr

# --- Page Setup ---
st.set_page_config(page_title="Voice Math Assistant", page_icon="🧮", layout="centered")
st.title("🧮 Multiplication Assistant Bot")
st.subheader("Practice tables 2 to 20 with text or voice!")


# --- Helper Function: Text-to-Speech (Speak Question) ---
def speak(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception:
        pass  # Failsafe if system audio driver isn't available


# --- Helper Function: Speech-to-Text (Listen to Answer) ---
def listen_for_answer():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙️ Listening... Speak your answer now!")
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
            text = recognizer.recognize_google(audio)
            return text
        except sr.WaitTimeoutError:
            st.warning("Listening timed out. Please try again.")
            return None
        except sr.UnknownValueError:
            st.warning("Couldn't understand what you said. Try again!")
            return None
        except Exception as e:
            st.error(f"Microphone error: {e}")
            return None


# --- Initialize Session State Variables ---
if "score" not in st.session_state:
    st.session_state.score = 0
if "total" not in st.session_state:
    st.session_state.total = 0
if "num1" not in st.session_state:
    st.session_state.num1 = random.randint(2, 20)
    st.session_state.num2 = random.randint(2, 20)
if "feedback" not in st.session_state:
    st.session_state.feedback = None


# --- Generate Next Question ---
def next_question():
    st.session_state.num1 = random.randint(2, 20)
    st.session_state.num2 = random.randint(2, 20)


# --- Process User Answer ---
def evaluate_answer(user_val):
    try:
        ans = int(user_val)
        correct = st.session_state.num1 * st.session_state.num2
        st.session_state.total += 1

        if ans == correct:
            st.session_state.score += 1
            st.session_state.feedback = ("success",
                                         f"✓ Correct! {st.session_state.num1} × {st.session_state.num2} = {correct}")
        else:
            st.session_state.feedback = ("error",
                                         f"✗ Incorrect. {st.session_state.num1} × {st.session_state.num2} = {correct}")

        next_question()
    except ValueError:
        st.session_state.feedback = ("warning", "Please provide a valid number!")


# --- UI: Scoreboard ---
col1, col2 = st.columns(2)
with col1:
    st.metric("Score", st.session_state.score)
with col2:
    st.metric("Total Asked", st.session_state.total)

st.divider()

# --- UI: Display Question ---
num1 = st.session_state.num1
num2 = st.session_state.num2

st.markdown(f"### What is **{num1} × {num2}**?")

# --- Voice Controls ---
col_speak, col_mic = st.columns(2)

with col_speak:
    if st.button("🔊 Read Question Out Loud"):
        speak(f"What is {num1} times {num2}?")

with col_mic:
    if st.button("🎙️ Answer with Voice"):
        spoken_text = listen_for_answer()
        if spoken_text:
            st.write(f"**You said:** '{spoken_text}'")
            # Extract digits in case user said words like "ninety eight"
            # Google Speech usually converts numbers to digits automatically
            evaluate_answer(spoken_text)
            st.rerun()

# --- UI: Text Input Alternative ---
with st.form("answer_form", clear_on_submit=True):
    user_input = st.text_input("Or type your answer here:", key="input_field")
    submit = st.form_submit_button("Submit Answer")

    if submit and user_input:
        evaluate_answer(user_input)
        st.rerun()

# --- Feedback Section ---
if st.session_state.feedback:
    msg_type, msg_text = st.session_state.feedback
    if msg_type == "success":
        st.success(msg_text)
    elif msg_type == "error":
        st.error(msg_text)
    else:
        st.warning(msg_text)