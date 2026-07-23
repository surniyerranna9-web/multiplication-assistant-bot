import streamlit as st
import random
import streamlit.components.v1 as components

# --- Page Setup ---
st.set_page_config(page_title="Voice Math Assistant", page_icon="🧮", layout="centered")
st.title("🧮 Multiplication Assistant Bot")
st.subheader("Practice tables 2 to 20 with text or voice!")

# --- Helper Function: Browser Text-to-Speech (HTML5 / JS) ---
def speak_in_browser(text):
    # Runs Web Speech API directly in the user's browser
    js_code = f"""
        <script>
            var msg = new SpeechSynthesisUtterance('{text}');
            window.speechSynthesis.speak(msg);
        </script>
    """
    components.html(js_code, height=0, width=0)

# --- Initialize Session State Variables ---
if "score" not in st.session_state:
    st.session_state.score = 0
if "total" not in st.session_state:
    st.session_state.total = 0
if "num1" not in st.session_state:
    st.session_state.num1 = random.randint(12, 19)
    st.session_state.num2 = random.randint(12, 19)
if "feedback" not in st.session_state:
    st.session_state.feedback = None

# --- Generate Next Question ---
def next_question():
    st.session_state.num1 = random.randint(12, 19)
    st.session_state.num2 = random.randint(12, 19)

# --- Process User Answer ---
def evaluate_answer(user_val):
    try:
        ans = int(user_val)
        correct = st.session_state.num1 * st.session_state.num2
        st.session_state.total += 1
        
        if ans == correct:
            st.session_state.score += 1
            st.session_state.feedback = ("success", f"✓ Correct! {st.session_state.num1} × {st.session_state.num2} = {correct}")
        else:
            st.session_state.feedback = ("error", f"✗ Incorrect. {st.session_state.num1} × {st.session_state.num2} = {correct}")
        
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

# Read aloud button
if st.button("🔊 Read Question Out Loud"):
    speak_in_browser(f"What is {num1} times {num2}?")

# Answer Input Form
with st.form("answer_form", clear_on_submit=True):
    user_input = st.text_input("Enter your answer:", key="input_field")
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
