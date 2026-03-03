import streamlit as st
from utils.chat_handler import (
    setup_session_state,
    render_chat_history,
    render_download_chat_history,
    handle_user_input
)
from utils.llm_handler import get_llm_chain
from utils.vectorstore_handler import get_or_create_vectorstore
import base64


# Default Values
MODEL_PROVIDER = "groq"
MODEL = "llama-3.1-8b-instant"

# PDF Route
DEFAULT_PDF = "data/MCi Info WebPage.pdf"


def get_base64_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()
    
def load_css():
    with open("styles/main.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="MCi Technology Asistente", layout="centered")
    logo_base64 = get_base64_image("assets/logo.png")
    st.markdown(f"""
    <h1 style="
        color:white;
        font-size:clamp(28px, 4vw, 42px);
        font-weight:600;
        margin-bottom:15px;
        max-width:900px;
        margin-left:auto;
        margin-right:auto;
        text-align:left;
    ">
        <img src="data:image/png;base64,{logo_base64}" 
            style="
                width:clamp(50px, 6vw, 70px);
                vertical-align:middle;
                margin-right:12px;
            ">
        Tu Futuro Asistente Inteligente de MCi Technology
    </h1>

    <p style="
        color:white;
        font-size:clamp(16px, 1.5vw, 20px);
        max-width:900px;
        margin:0 auto;
        line-height:1.6;
        opacity:0.9;
        text-align:left;
    ">
        ¡Soy un experto en su empresa! Pregúntame cualquier cosa sobre MCi Technology 🤔<br>
        Por favor siempre menciona MCi Technology en tus preguntas.
    </p>
    """, unsafe_allow_html=True)
    load_css()
    # Start session state
    setup_session_state()

    # Download chat history button
    if st.session_state.chat_history:
        render_download_chat_history()

    # load PDF into vectorstore if not already done
    if "vector_store" not in st.session_state or st.session_state.vector_store is None:

        with st.spinner("Preparando base de conocimiento..."):
            vectorstore = get_or_create_vectorstore(
                uploaded_files=[DEFAULT_PDF],
                model_provider=MODEL_PROVIDER
            )

            st.session_state.vector_store = vectorstore


    # Last chat history check
    if st.session_state.get("chat_history", []):
        render_chat_history()



    # input handler (just initialize chain if vectorstore is ready)
    if st.session_state.get("vector_store"):
      handle_user_input(MODEL_PROVIDER, MODEL, get_llm_chain(MODEL_PROVIDER, MODEL, st.session_state.get("vector_store")))


if __name__ == "__main__":
    main()