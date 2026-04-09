import streamlit as st
import requests

API = "http://127.0.0.1:8000"

st.title("🧠 Enterprise AI Policy Assistant")

if "user" not in st.session_state:
    st.session_state.user = None

menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

if menu == "Register":
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    r = st.selectbox("Role", ["admin", "hr", "employee"])

    if st.button("Register"):
        res = requests.post(f"{API}/register", json={
            "username": u,
            "password": p,
            "role": r
        })
        st.success(res.json())

if menu == "Login":
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        res = requests.post(f"{API}/login", json={
            "username": u,
            "password": p
        }).json()

        if "user_id" in res:
            st.session_state.user = res
        else:
            st.error(res)

if st.session_state.user:
    st.success(f"Logged in as {st.session_state.user['role']}")

    q = st.text_input("Ask your question")

    if st.button("Ask"):
        res = requests.post(f"{API}/ask", json={
            "user_id": st.session_state.user["user_id"],
            "query": q
        })

        st.write(res.json()["answer"])