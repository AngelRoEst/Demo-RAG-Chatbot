"""
Chat Section Module
--------------------

This module handles all logic related to chat functionalities, including:
- Initializing session state
- Rendering chat history
- Handling user queries and responses
- Displaying uploaded PDF files
- Downloading chat history

All UI components are built with Streamlit widgets.
"""

import pandas as pd
import streamlit as st

from datetime import datetime



def setup_session_state():
  """
  Initialize necessary Streamlit session state variables if they are not already defined.
  Ensures stable app behavior across reruns.
  """
  for key, default in {
    "chat_history": [],             # Stores tuples of (question, answer, provider, model, pdfs, timestamp)
    "vector_store": None,           # Stores the vector store instance for PDF embeddings
    "pdf_files": [],                # Currently submitted PDF files
    "last_provider": None,          # Tracks last selected provider for dynamic reloading
    "unsubmitted_files": False,     # Tracks whether new files were uploaded but not submitted
    "uploader_key": 0               # Used to reset file_uploader widget
  }.items():
    if key not in st.session_state:
      st.session_state[key] = default

def render_chat_history():
  """
  Display all previous user and AI messages from chat history.
  """
  for q, a, *_ in st.session_state.get("chat_history", []):
    with st.chat_message("user"):
      st.markdown(q)
    with st.chat_message("ai"):
      st.markdown(a)

      

def handle_user_input(model_provider, model, chain):

    disable_question_input = (
        st.session_state.get("unsubmitted_files", False)
        or not st.session_state.get("vector_store")
        or not chain
    )

    def submit_question():
        question = st.session_state.custom_chat_input

        if not question:
            return

        try:
            with st.spinner("Pensando..."):
                output = chain.invoke({"input": question})["answer"]

            pdf_names = [
                f.name for f in st.session_state.get("pdf_files", [])
            ]

            # Save on history: question, answer, provider, model, pdf names, timestamp
            st.session_state.chat_history.append(
                (
                    question,
                    output,
                    model_provider,
                    model,
                    pdf_names,
                    datetime.now(),
                )
            )

        except Exception as e:
            st.error(f"Error: {str(e)}")

        # Limpiar input
        st.session_state["custom_chat_input"] = ""

    st.text_input(
        "",
        key="custom_chat_input",
        placeholder="💬 Pregunta sobre MCi Technology (ej. ¿Cuál es la misión de MCi Technology?)",
        disabled=disable_question_input,
        on_change=submit_question,
        label_visibility="collapsed",
    )


def render_uploaded_files_expander():
  """
  Displays the list of successfully uploaded PDF files in an expander.
  Shown only if files are submitted and not pending.
  """
  uploaded_files = st.session_state.get(f"uploaded_files_{st.session_state.uploader_key}", [])
  if uploaded_files and not st.session_state.get("unsubmitted_files"):
    with st.expander("📎 Archivos PDF Cargados:"):
      for f in uploaded_files:
        st.markdown(f"- {f.name}")

def render_download_chat_history():
  """
  Adds a button to download chat history as a CSV file with columns: 
  Question, Answer, Model, Model Name, PDF File(s), and Timestamp.
  """
  df = pd.DataFrame(
    st.session_state.chat_history,
    columns=["Question", "Answer", "Model", "Model Name", "PDF File", "Timestamp"]
  )

  with st.expander("📎 Descargar historial de chat:"):
    st.download_button(
        "📥 Descargar historial de chat",
        data=df.to_csv(index=False),
        file_name="chat_history.csv",
        mime="text/csv"
    )
