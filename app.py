import streamlit as st
from utils.chat_handler import (
    setup_session_state,
    render_chat_history,
    render_download_chat_history,
    handle_user_input
)
from utils.llm_handler import get_llm_chain
from utils.vectorstore_handler import get_or_create_vectorstore

# Valores por defecto
MODEL_PROVIDER = "groq"
MODEL = "llama-3.1-8b-instant"

# Ruta del PDF cargado automáticamente
DEFAULT_PDF = "data/MCi Info WebPage.pdf"


def main():
    st.set_page_config(page_title="MCi Technology Asistente", layout="centered")

    st.title("🤖 Asistente Inteligente de MCi Technology")
    st.caption("¡Soy un experto en su empresa! Preguntame cualquier cosa sobre MCi Technology 🤔")



    # Inicializar estado
    setup_session_state()

    # Descargar historial
    if st.session_state.chat_history:
        render_download_chat_history()

    # Cargar PDF automáticamente si no existe vectorstore
    if "vector_store" not in st.session_state or st.session_state.vector_store is None:

        with st.spinner("Preparando base de conocimiento..."):
            vectorstore = get_or_create_vectorstore(
                uploaded_files=[DEFAULT_PDF],
                model_provider=MODEL_PROVIDER
            )

            st.session_state.vector_store = vectorstore


    # Render chat previo
    if st.session_state.get("chat_history", []):
        render_chat_history()

    # Chat activo
    if st.session_state.get("vector_store"):
      handle_user_input(MODEL_PROVIDER, MODEL, get_llm_chain(MODEL_PROVIDER, MODEL, st.session_state.get("vector_store")))


if __name__ == "__main__":
    main()