import streamlit as st
import base64
import os
from PIL import Image
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

# ---------------------------
# 🔑 GEMINI API KEY
# ---------------------------
os.environ["GOOGLE_API_KEY"] = "AIzaSyCwGSEm5X_JxJnfZ9JR59VXbt9YzGh2wn4"

# ---------------------------
# 🤖 GEMINI MODEL
# ---------------------------
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.5
)

# ---------------------------
# 🧠 LANGGRAPH NODE
# ---------------------------
def analyze_image(state):
    image_base64 = state.get("image_base64")
    if not image_base64:
        return {"description": "❌ No image data received."}

    message = HumanMessage(content=[
        {"type": "text", "text": """Analyze this image and provide:
1. Scene description
2. Objects
3. Nutrition facts label
4. Food components
5. People/actions
6. Colors
7. Final summary
         """},
        {"type": "image_url", "image_url": f"data:image/jpeg;base64,{image_base64}"}
    ])

    response = llm.invoke([message])
    return {"description": response.content if response else "❌ Empty response"}

# ---------------------------
# 🔗 LANGGRAPH SETUP
# ---------------------------
graph = StateGraph(dict)
graph.add_node("image_analysis", analyze_image)
graph.set_entry_point("image_analysis")
graph.add_edge("image_analysis", END)
app_graph = graph.compile()

# ---------------------------
# 🌐 STREAMLIT UI
# ---------------------------
st.set_page_config(page_title="Food Analyzer", layout="centered")
st.title("🍔 Smart Food Image Analyzer")

# Session state
if "analysis_text" not in st.session_state:
    st.session_state.analysis_text = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Upload
uploaded_file = st.file_uploader("Upload Food Image", type=["jpg", "png", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_column_width=True)

    if st.button("Analyze Image"):
        with st.spinner("Analyzing..."):
            uploaded_file.seek(0)
            image_base64 = base64.b64encode(uploaded_file.read()).decode("utf-8")
            result = app_graph.invoke({"image_base64": image_base64})
            st.session_state.analysis_text = result["description"]

# ---------------------------
# 📄 DROPDOWN ANALYSIS
# ---------------------------
if st.session_state.analysis_text:
    with st.expander("📄 View Image Analysis"):
        st.write(st.session_state.analysis_text)

    # ---------------------------
    # 💬 CHAT UI (Better Layout)
    # ---------------------------
    st.subheader("💬 Ask Questions")

    user_question = st.text_input("Type your question...")

    if st.button("Get Answer") and user_question:
        with st.spinner("Thinking..."):
            prompt = f"""
            Image Analysis:
            {st.session_state.analysis_text}

            Previous Chat:
            {st.session_state.chat_history}

            Question: {user_question}
            """

            response = llm.invoke([HumanMessage(content=prompt)])
            answer = response.content

            st.session_state.chat_history.append((user_question, answer))

    # ---------------------------
    # 🧾 CHAT DISPLAY (CARD STYLE)
    # ---------------------------
    for q, a in reversed(st.session_state.chat_history):
        st.markdown(f"""
        <div style='
            background-color:#1e1e1e;
            padding:15px;
            border-radius:10px;
            margin-bottom:10px;'>
            <b>🧑 You:</b><br>{q}
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style='
            background-color:#2e7d32;
            padding:15px;
            border-radius:10px;
            margin-bottom:20px;'>
            <b>🤖 AI:</b><br>{a}
        </div>
        """, unsafe_allow_html=True)

