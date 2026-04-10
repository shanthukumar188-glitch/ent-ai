import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Enterprise AI", layout="wide")

# ================= SESSION =================
if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None


# ================= LOGIN =================
def login_page():
    st.title("🔐 Enterprise Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        try:
            res = requests.post(
                f"{API_URL}/login",
                json={"username": username, "password": password},
                timeout=5
            )

            # 🔥 SAFE JSON HANDLING
            if res.status_code == 200:
                try:
                    data = res.json()
                except:
                    st.error("Invalid server response")
                    return

                if "user_id" in data:
                    st.session_state.user = data
                    st.success(f"Logged in as {data['role']}")
                    st.rerun()
                else:
                    st.error(data.get("error", "Invalid credentials"))

            else:
                st.error(f"Backend error: {res.text}")

        except requests.exceptions.Timeout:
            st.error("⏱️ Server timeout (DB not reachable)")

        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend")

        except Exception as e:
            st.error(f"Error: {str(e)}")


# ================= SIDEBAR =================
def sidebar():
    st.sidebar.title("💬 Conversations")

    try:
        res = requests.get(
            f"{API_URL}/conversations/{st.session_state.user['user_id']}",
            timeout=5
        )

        if res.status_code == 200:
            conversations = res.json()

            for conv in conversations:
                if st.sidebar.button(conv["id"][:8]):
                    load_conversation(conv["id"])

    except:
        st.sidebar.warning("⚠️ Cannot load history")

    if st.sidebar.button("➕ New Chat"):
        st.session_state.messages = []
        st.session_state.conversation_id = None
        st.rerun()


# ================= LOAD CHAT =================
def load_conversation(conv_id):
    try:
        res = requests.get(f"{API_URL}/messages/{conv_id}", timeout=5)
        msgs = res.json()

        st.session_state.messages = []

        for m in msgs:
            st.session_state.messages.append({"role": "user", "content": m["question"]})
            st.session_state.messages.append({"role": "assistant", "content": m["answer"]})

        st.session_state.conversation_id = conv_id
        st.rerun()

    except:
        st.error("Failed to load conversation")


# ================= CHAT =================
def chat_page():
    st.title("🤖 Enterprise Assistant")
    st.caption(f"Logged in as: {st.session_state.user['role']}")

    sidebar()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    query = st.chat_input("Ask about policies...")

    if query:
        st.session_state.messages.append({"role": "user", "content": query})

        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={
                        "user_id": st.session_state.user["user_id"],
                        "query": query
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No response")

                    st.markdown(answer)

                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                else:
                    st.error("Backend error")

            except Exception as e:
                st.error(f"Error: {str(e)}")


# ================= ROUTING =================
if not st.session_state.user:
    login_page()
else:
    chat_page()