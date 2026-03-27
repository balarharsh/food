import streamlit as st
import base64
import os
from PIL import Image

# LangGraph + Gemini
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

# ---------------------------
# 🔑 SET YOUR GEMINI API KEY
# ---------------------------
os.environ["GOOGLE_API_KEY"] = "AIzaSyBfKeQ1MzSm0IkrwvJAadI1w1PRKmmRfgw"

# ---------------------------
# 🤖 GEMINI MODEL
# ---------------------------
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",  # 👈 updated model
    temperature=0.5
)

# ---------------------------
# 🧠 LANGGRAPH NODE
# ---------------------------
def analyze_image(state):
    try:
        image_base64 = state.get("image_base64")

        if not image_base64:    
            return {"description": "❌ No image data received."}

        message = HumanMessage(content=[
            {
                "type": "text",
                "text": """Analyze this image and provide:
                1. Scene description
                2. Objects
                3. People/actions
                4. Colors
                5. Text (OCR)
                6. Final summary
                7. nutrition facts label
                8. food components"""
            },
            {
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{image_base64}"
            }
        ])

        response = llm.invoke([message])

        return {
            "description": response.content if response else "❌ Empty response from Gemini"
        }

    except Exception as e:
        return {"description": f"❌ Error: {str(e)}"}


# ---------------------------
# 🔗 LANGGRAPH SETUP
# ---------------------------
graph = StateGraph(dict)

graph.add_node("image_analysis", analyze_image)

# ✅ REQUIRED FLOW
graph.set_entry_point("image_analysis")
graph.add_edge("image_analysis", END)

app_graph = graph.compile()

# ---------------------------
# 🌐 STREAMLIT UI
# ---------------------------
st.set_page_config(page_title="Image Analyzer", layout="centered")

st.title("🧠 Image Analyzer (Gemini + LangGraph)")
st.write("Upload an image and get a full AI description.")

uploaded_file = st.file_uploader("📤 Upload Image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file)

    # ✅ FIXED warning
    st.image(image, caption="Uploaded Image", width="stretch")

    if st.button("🔍 Analyze Image"):
        with st.spinner("Analyzing image..."):

            # ✅ RESET POINTER
            uploaded_file.seek(0)

            # Encode image
            image_base64 = base64.b64encode(uploaded_file.read()).decode("utf-8")

            # Run graph
            result = app_graph.invoke({
                "image_base64": image_base64
            })

            # ---------------------------
            # ✅ SAFE OUTPUT HANDLING
            # ---------------------------
            st.subheader("📄 Analysis Result")

            if result is None:
                st.error("❌ Graph returned None (check API key or model)")
            elif "description" in result:
                st.write(result["description"])
            else:
                st.write(result)