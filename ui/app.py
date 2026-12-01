import requests
import streamlit as st
import re
API_URL = "http://127.0.0.1:8000/chat"


st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="centered")
st.title("🎬 Movie Recommender Chatbot")
st.caption("Ask for movies like a title, or describe what you want to watch.")


# ---------- sidebar ---------- ------







# - 

with st.sidebar:
    st.header("Try these")
    examples = [
        "movies like Avatar",
        "movies like The Dark Knight",
        "funny family movie with animals",
        "space adventure with robots",
        "romantic movie set in Paris",
        "Adventure movie like Jumanji",
        "Si-Fi movie like Avatar",
    ]
    clicked = None
    for ex in examples:
        if st.button(ex, use_container_width=True):
            clicked = ex
    st.divider()


    if st.button(" 🗑️ Clear chatt", use_container_width=True):
        st.session_state.pop("history", None)
        st.rerun()


if "history" not in st.session_state:
    
    st.session_state.history = [
        {
            "role": "assistant",
            "text": "Hi! Ask me for **movies like Avatar** or describe what you feel like watching.",
            "movies": [],
        }
    ]


def show_movies(movies):
    for mv in movies:
        with st.container(border=True):
            st.markdown(f"**{mv['title']}**")
            st.caption(f"{mv['genre_list']}  •  ⭐ {mv['vote_average']}")


# ---------- show history ----------
for h in st.session_state.history:
    with st.chat_message(h["role"]):
        st.markdown(h["text"])
        show_movies(h["movies"])

# ---------- new message ----------
prompt = st.chat_input("What do you want to watch?") or clicked

if prompt:
    st.session_state.history.append({"role": "user", "text": prompt, "movies": []})
    try:
        resp = requests.post(API_URL, json={"message": prompt}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        bot = {"role": "assistant", "text": data["reply"], "movies": data["movies"]}
    except requests.exceptions.RequestException:
        bot = {
            "role": "assistant",
            "text": "⚠️ I can't reach your connection and connect to the API. Make sure `uvicorn api.main:app --reload` is running.",
            "movies": [],
        }
    st.session_state.history.append(bot)
    st.rerun()