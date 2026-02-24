from utils.config import GROQ_API_KEY

from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains import create_retrieval_chain

from langchain_classic.chains.combine_documents import create_stuff_documents_chain

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq


def get_llm_chain(model_provider, model, vectorstore):
  """
  Builds and returns a LangChain RAG (Retrieval-Augmented Generation) chain.

  Parameters:
  - model_provider (str): The provider for the LLM ("groq" or "gemini").
  - model (str): The specific model name (e.g. "gemini-2.0-flash", "llama-3.1-8b-instant").
  - vectorstore (VectorStore): A Chroma vectorstore object for document retrieval.

  Returns:
  - A LangChain retrieval chain object that takes user input, retrieves relevant
    context from vectorstore, and generates a response using the selected LLM.

  Example flow:
  - User asks: "What is LangChain?"
  - The chain retrieves top 3 chunks from PDF using vectorstore.
  - It inserts those chunks into the prompt as {context}.
  - The selected LLM (e.g. Gemini or Groq) responds using this context.
  """
  # Define prompt template with system and user message format
  prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer as detailed as possible using the context below. If unknown, say 'I don't know.'"),
    ("human", "Context:\n{context}\n\n\nQuestion:\n{input}")
  ])

  if not model:
    return None
    # raise ValueError("Model must be selected before initializing the LLM chain.")

  # Initialize LLM instance based on provider

  llm = ChatGroq(model=model, api_key=GROQ_API_KEY)

  # Convert vectorstore into a retriever, pulling top 3 relevant chunks
  retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

  # Build the full RAG chain: retrieval + prompt + LLM
  chain = create_retrieval_chain(
    retriever,
    create_stuff_documents_chain(llm, prompt=prompt)
  )

  return chain
