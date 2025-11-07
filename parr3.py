
import random
import string
import streamlit as st

st.set_page_config(page_title="Advanced Password Generator", layout="centered")

# ----- HEADER -----
st.title("🔐 Advanced Password Generator")
st.write("Generate ultra-secure passwords with strength meter, history, copy & download.")

# ----- SESSION STATE: history -----
if "history" not in st.session_state:
    st.session_state.history = []  # will store last passwords (most recent first)

# ----- INPUTS -----
length = st.slider("Select password length:", 4, 50, 12)
include_digits = st.checkbox("Include digits (0-9)", True)
include_symbols = st.checkbox("Include symbols (! @ # etc.)", True)
avoid_ambiguous = st.checkbox("Avoid ambiguous chars (O,0,I,l,1)", True)

# ----- CHARSET -----
letters = string.ascii_letters
digits = string.digits
symbols = string.punctuation

def build_charset(include_digits, include_symbols, avoid_ambiguous):
    chars = letters
    if include_digits:
        chars += digits
    if include_symbols:
        chars += symbols
    if avoid_ambiguous:
        ambiguous = set("O0Il1")
        chars = "".join(ch for ch in chars if ch not in ambiguous)
    return chars

chars = build_charset(include_digits, include_symbols, avoid_ambiguous)

# ----- STRENGTH FUNCTION (returns score 0-100) -----
def strength_score(pw):
    score = 0
    # length contribution (up to 40 points)
    if len(pw) >= 8:
        score += min(40, (len(pw) - 4) * 5)  # 5 points per char over 4 up to cap
    else:
        score += int(len(pw) / 4 * 10)

    # character classes (15 points each)
    if any(c.islower() for c in pw): score += 15
    if any(c.isupper() for c in pw): score += 15
    if any(c.isdigit() for c in pw): score += 15
    if any(c in symbols for c in pw): score += 15

    # penalize common weak patterns (small penalty)
    lowers = sum(1 for c in pw if c.islower())
    uppers = sum(1 for c in pw if c.isupper())
    if lowers == len(pw) or uppers == len(pw):
        score = max(score - 20, 0)

    # clamp to 0-100
    return max(0, min(100, score))

# ----- GENERATE -----
password = ""
if st.button("🔄 Generate Password"):
    if not chars:
        st.error("Select at least one character set (letters/digits/symbols).")
    else:
        password = "".join(random.choice(chars) for _ in range(length))
        # save to history (most recent first) and keep last 10
        st.session_state.history.insert(0, password)
        st.session_state.history = st.session_state.history[:10]

# If password was generated in this run show it (or if user refreshes, empty)
if password:
    # show password and copy button (JS)
    st.success("Your Password:")
    st.code(password, language="text")

    # Copy to clipboard using JS (works in browser)
    copy_js = f"""
    <script>
    function copyToClipboard(text) {{
      navigator.clipboard.writeText(text).then(function() {{
        // success
      }}, function() {{
        // fail
      }});
    }}
    </script>
    <button onclick='copyToClipboard("{password}")'>Copy to clipboard</button>
    """
    st.markdown(copy_js, unsafe_allow_html=True)

    # Strength
    score = strength_score(password)
    st.progress(score / 100)
    if score < 35:
        st.warning(f"Strength: {score}% — Weak")
    elif score < 65:
        st.info(f"Strength: {score}% — Medium")
    elif score < 85:
        st.success(f"Strength: {score}% — Strong")
    else:
        st.success(f"Strength: {score}% — Ultra-Strong 💪")

    # Download single password
    st.download_button("⬇️ Download password (.txt)", password, file_name="password.txt", mime="text/plain")

# ----- Show history if exists -----
if st.session_state.history:
    st.write("### 🔁 Recent Passwords (last 10)")
    # show as simple list
    for i, pw in enumerate(st.session_state.history, start=1):
        st.write(f"{i}. `{pw}`")
    # allow downloading whole history
    history_text = "\n".join(st.session_state.history)
    st.download_button("⬇️ Download history (.txt)", history_text, file_name="password_history.txt", mime="text/plain")

# ----- Footer help -----
st.info("Tip: Use the copy button to paste the password into your password manager. Avoid reusing passwords.")

