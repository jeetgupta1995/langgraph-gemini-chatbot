import os
import uuid
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

load_dotenv()

st.set_page_config(page_title="LangGraph Gemini Chatbot", page_icon="🤖", layout="centered")
st.title("🤖 GenAI Q&A Chatbot")
st.caption("Powered by Google Gemini + LangGraph | Free-tier availability subject to limits")

api_key = os.getenv("GOOGLE_API_KEY", "").strip()
model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
temperature = float(os.getenv("TEMPERATURE", "0.2"))

if not api_key:
    st.error("GOOGLE_API_KEY is missing. Add it to your .env file (local) or Render Environment settings (deployment).")
    st.stop()

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]

@st.cache_resource
def build_graph():
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        temperature=temperature,
        google_api_key=api_key,
    )

    def answer(state: ChatState):
        system = (
            "You are a helpful, accurate Q&A assistant. "
            "Answer clearly and directly. If you are unsure, say so. "
            "Use the conversation history when relevant."
        )
        response = llm.invoke([("system", system)] + state["messages"])
        return {"messages": [response]}

    workflow = StateGraph(ChatState)
    workflow.add_node("answer", answer)
    workflow.add_edge(START, "answer")
    workflow.add_edge("answer", END)
    return workflow.compile(checkpointer=InMemorySaver())

graph = build_graph()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("Chat settings")
    st.write(f"**Provider:** Google Gemini")
    st.write(f"**Model:** `{model_name}`")
    if st.button("Start new conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()
    st.caption("Conversation memory is held in server memory. Restarting the app clears it.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask your question...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                result = graph.invoke(
                    {"messages": [HumanMessage(content=prompt)]},
                    config={"configurable": {"thread_id": st.session_state.thread_id}},
                )
                answer_text = result["messages"][-1].content
                if isinstance(answer_text, list):
                    answer_text = "\n".join(
                        part.get("text", str(part)) if isinstance(part, dict) else str(part)
                        for part in answer_text
                    )
                st.markdown(answer_text)
                st.session_state.messages.append({"role": "assistant", "content": answer_text})
            except Exception as exc:
                error_text = str(exc)
                st.error(f"Request failed: {error_text}")
                if "429" in error_text or "quota" in error_text.lower():
                    st.info("Gemini free-tier quota/rate limit may have been reached. Check Google AI Studio usage and try again after the quota resets, or select another available model.")
                else:
                    st.info("Check GOOGLE_API_KEY, model availability, Google AI Studio quota, and Render logs.")
