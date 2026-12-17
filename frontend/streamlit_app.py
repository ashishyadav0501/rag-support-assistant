"""
Simple chat UI for the RAG assistant. Talks to the FastAPI backend over HTTP.

Run with:
    streamlit run frontend/streamlit_app.py

Make sure the backend is running first:
    uvicorn app.main:app --reload --port 8000
"""

import os
import requests
import streamlit as st

API_URL = os.environ.get("RAG_API_URL", "http://localhost:8000")

st.set_page_config(page_title="Support Assistant", page_icon="💬")
st.title("💬 Nimbus Cloud Support Assistant")
st.caption("Answers are generated only from the indexed support docs, with sources cited.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("Ask a question about Nimbus Cloud..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching docs and generating answer..."):
            try:
                resp = requests.post(f"{API_URL}/ask", json={"question": question}, timeout=30)
                resp.raise_for_status()
                data = resp.json()
                answer = data["answer"]
                sources = data["sources"]
                latency = data["latency_seconds"]

                full_response = answer
                if sources:
                    full_response += "\n\n**Sources:** " + ", ".join(sources)
                full_response += f"\n\n*({latency}s)*"

                st.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except requests.exceptions.RequestException as e:
                error_msg = f"Could not reach the backend at {API_URL}. Is it running? ({e})"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
