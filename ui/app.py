import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/recommend"

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="centered")
st.title("🎬 Movie Recommender")
st.caption("Ask for movies like a title, or describe what you want to watch.")

# ---------- sidebar ----------
with st.sidebar:
    st.header("Try these")
    examples = [
        "movies like Avatar",
        "movies like The Dark Knight",
        "funny family movie with animals",
        "space adventure with robots",
        "romantic movie set in Paris",
        "adventure movies like Jumanji",
        "sci-fi movies like Avatar",
    ]
    clicked = None
    for ex in examples:
        if st.button(ex, use_container_width=True):
            clicked = ex
    st.divider()
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.pop("history", None)
        st.rerun()

# ---------- chat state ----------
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
        resp = requests.post(API_URL, json={"query": prompt}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        bot = {"role": "assistant", "text": data["message"], "movies": data["movies"]}
    except requests.exceptions.ConnectionError:
        bot = {
            "role": "assistant",
            "text": "⚠️ I can't reach the API. Make sure `python -m uvicorn api.main:app --reload` is running.",
            "movies": [],
        }
    except requests.exceptions.RequestException as e:
        bot = {
            "role": "assistant",
            "text": f"⚠️ The API returned an error: {e}",
            "movies": [],
        }
    st.session_state.history.append(bot)
    st.rerun()