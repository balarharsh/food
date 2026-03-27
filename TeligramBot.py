import os
import base64
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)

from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

# ---------------------------
# 🔑 KEYS (⚠️ keep secret)
# ---------------------------
TELEGRAM_BOT_TOKEN = "8679324884:AAEiKeuxEj_pOOaXQl7XDwH2aHGFQige0No"
os.environ["GOOGLE_API_KEY"] = "AIzaSyCHmqoyJ0HD75ttoJtU2VwkA7glXWPcBEI"

# ---------------------------
# 🤖 MODEL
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
        return {"description": "❌ No image data", "is_food": False}

    message = HumanMessage(content=[
        {"type": "text", "text": "Describe this image in detail."},
        {"type": "image_url", "image_url": f"data:image/jpeg;base64,{image_base64}"}
    ])

    response = llm.invoke([message])
    description = response.content

    check = llm.invoke([HumanMessage(content=[
        {"type": "text", "text": "Is this image food? Answer only YES or NO."},
        {"type": "image_url", "image_url": f"data:image/jpeg;base64,{image_base64}"}
    ])])

    is_food = "yes" in check.content.lower()

    return {
        "description": description,
        "is_food": is_food
    }

# ---------------------------
# 🔗 LANGGRAPH SETUP
# ---------------------------
graph = StateGraph(dict)
graph.add_node("image_analysis", analyze_image)
graph.set_entry_point("image_analysis")
graph.add_edge("image_analysis", END)
app_graph = graph.compile()

# ---------------------------
# 🧠 MEMORY
# ---------------------------
user_memory = {}
chat_history = {}
user_food_flag = {}

# ---------------------------
# 🎨 FORMAT RESPONSE (NEW)
# ---------------------------
def format_food_response(text):
    text = text.replace("**", "")
    text = text.replace("*   ", "• ")
    text = text.replace("\n\n\n", "\n\n")

    return f"""
🍽️ Food Details

━━━━━━━━━━━━━━━

{text}

━━━━━━━━━━━━━━━
"""

# ---------------------------
# ▶️ START
# ---------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hello!\n\n📸 Send an image of food\n💬 Or ask me anything!"
    )

# ---------------------------
# 📸 IMAGE HANDLER
# ---------------------------
async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.message.chat_id

        photo = update.message.photo[-1]
        file = await photo.get_file()

        image_bytes = await file.download_as_bytearray()
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        await update.message.reply_text("⏳ Analyzing image...")

        result = app_graph.invoke({"image_base64": image_base64})

        analysis = result["description"]
        is_food = result.get("is_food", False)

        user_memory[user_id] = analysis
        user_food_flag[user_id] = is_food
        chat_history[user_id] = []

        if not is_food:
            summary_prompt = f"""
Summarize this image description in 2-3 short lines:

{analysis}
"""
            summary = llm.invoke([HumanMessage(content=summary_prompt)]).content

            await update.message.reply_text(
                "🤖 Not a food image.\n\n" + summary
            )
            return

        keyboard = [
            [
                InlineKeyboardButton("🍔 Food Info", callback_data="food_info"),
                InlineKeyboardButton("🧾 Recipe", callback_data="recipe"),
            ],
            [
                InlineKeyboardButton("🔥 Calories", callback_data="calories"),
                InlineKeyboardButton("🧂 Ingredients", callback_data="ingredients"),
            ],
            [
                InlineKeyboardButton("📊 Full Info", callback_data="full_info"),
            ]
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text("🍽️ Food detected!")
        await update.message.reply_text(
            "👇 Choose what you want:",
            reply_markup=reply_markup
        )

    except Exception as e:
        print("❌ Error:", e)
        await update.message.reply_text("❌ Error analyzing image")

# ---------------------------
# 🔘 BUTTON HANDLER
# ---------------------------
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()

        user_id = query.message.chat_id
        analysis = user_memory.get(user_id, "No image data")
        is_food = user_food_flag.get(user_id, False)

        if not is_food:
            await query.message.reply_text("❌ Send a food image first")
            return

        processing_msg = await query.message.reply_text("⏳ Processing...")

        action = query.data

        if action == "food_info":
            prompt = f"Give detailed food information from this:\n{analysis}"

        elif action == "recipe":
            prompt = f"Give a step-by-step recipe for this food:\n{analysis}"

        elif action == "calories":
            prompt = f"Estimate calories and nutrition breakdown:\n{analysis}"

        elif action == "ingredients":
            prompt = f"List all ingredients used in this food:\n{analysis}"

        elif action == "full_info":
            prompt = f"""
Give complete detailed information about this food:

Include:
- Dish name
- Description
- Ingredients
- Step-by-step recipe
- Calories & nutrition
- Origin (country/culture)
- Variations
- Serving suggestions

Food data:
{analysis}
"""

        else:
            prompt = "Invalid option"

        response = llm.invoke([HumanMessage(content=prompt)])
        answer = response.content

        await processing_msg.delete()

        keyboard = [
            [
                InlineKeyboardButton("🍔 Food Info", callback_data="food_info"),
                InlineKeyboardButton("🧾 Recipe", callback_data="recipe"),
            ],
            [
                InlineKeyboardButton("🔥 Calories", callback_data="calories"),
                InlineKeyboardButton("🧂 Ingredients", callback_data="ingredients"),
            ],
            [
                InlineKeyboardButton("📊 Full Info", callback_data="full_info"),
            ]
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        formatted = format_food_response(answer)

        await query.message.reply_text(
            formatted[:4000],
            reply_markup=reply_markup
        )

    except Exception as e:
        print("❌ Button Error:", e)
        await query.message.reply_text("❌ Error processing request")

# ---------------------------
# 💬 CHAT HANDLER
# ---------------------------
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.message.chat_id
        user_text = update.message.text

        greeting = ""
        if user_text.lower() in ["hi", "hello", "hey"]:
            greeting = "👋 Hello! I can help with food 🍔 or any question 💬"

        analysis = user_memory.get(user_id, None)
        is_food = user_food_flag.get(user_id, False)
        history = chat_history.get(user_id, [])

        msg = await update.message.reply_text("⏳ Processing...")

        short_mode = not is_food or not analysis

        prompt = f"""
You are a smart AI assistant and food expert.

Image Analysis:
{analysis if (analysis and is_food) else "No useful food image"}

Previous Chat:
{history}

User Question:
{user_text}

Instructions:
- ALWAYS answer the user question
- If NO image → give SHORT answer (2-3 lines)
- If image exists but NOT food → give SHORT answer
- If image is food AND question is food-related → give detailed answer
- If user asks FULL info → include full details
- Keep answer clear and helpful

{"Give a SHORT answer in 2-3 lines only." if short_mode else ""}

Answer:
"""

        response = llm.invoke([HumanMessage(content=prompt)])
        answer = response.content

        await msg.delete()

        if user_id not in chat_history:
            chat_history[user_id] = []

        chat_history[user_id].append((user_text, answer))

        final_answer = f"{greeting}\n\n{answer}" if greeting else answer

        clean_text = final_answer.replace("**", "").replace("\n\n\n", "\n\n")

        await update.message.reply_text(clean_text[:4000])

    except Exception as e:
        print("❌ Error:", e)
        await update.message.reply_text("❌ Error processing question")

# ---------------------------
# 🚀 MAIN
# ---------------------------
def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("🤖 Bot running...")
    app.run_polling()

# ---------------------------
# ▶️ RUN
# ---------------------------
if __name__ == "__main__":
    main()