#  AI Image & Food Analyzer (Gemini + LangGraph + Telegram Bot)

##  Overview

This project is an **AI-powered Image Analyzer** that can:

* Analyze any uploaded image
* Detect food items 
* Provide detailed food insights (recipe, calories, ingredients)
* Answer follow-up questions via chat
* Run as both a **Streamlit Web App** and a **Telegram Bot**

Built using **LangGraph + Google Gemini**, this project demonstrates real-world multimodal AI applications.

__________________________________________________________________________________________________________________________________________________


##  Features

###  Image Analysis

* Scene description
* Object detection
* People & actions
* Colors & details
* OCR (text extraction)
* Final summary

###  Food Intelligence

* Detect if image contains food
* Generate:

  *  Food details
  *  Recipe
  *  Calories & nutrition
  *  Ingredients
  *  Full detailed report

###  Chat System

* Ask questions about the image
* Context-aware responses
* Maintains chat history

###  Telegram Bot

* Send image directly to bot
* Interactive buttons for food queries
* Smart responses based on user input

__________________________________________________________________________________________________________________________________________________


##  Tech Stack

* Frontend: Streamlit
* LLM: Google Gemini (gemini-2.5-flash)
* Framework: LangGraph
* AI Integration: LangChain
* Image Processing: Pillow
* Bot Framework: python-telegram-bot

__________________________________________________________________________________________________________________________________________________


##  Installation

### Install all dependencies:

```bash id="j2k9la"
pip install streamlit langgraph langchain-core langchain-google-genai python-dotenv pillow python-telegram-bot
```

__________________________________________________________________________________________________________________________________________________


##  Project Structure

```id="v8l1px"
├── app.py              # Streamlit Image Analyzer
├── test.py             # Advanced UI + Chat version
├── TeligramBot.py      # Telegram Bot implementation
├── requirements.txt    # Dependencies
├── .env                # API keys (keep private)
└── README.md           # Documentation
```

__________________________________________________________________________________________________________________________________________________


##  Setup

###  Add API Keys

Create a `.env` file:

```id="m8x2re"
GOOGLE_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

 **Important:** Never expose API keys publicly.

__________________________________________________________________________________________________________________________________________________


##  Run the Project

###  Run Streamlit App

```bash id="u2q7zd"
streamlit run app.py
```

OR

```bash id="d3r8nm"
streamlit run test.py
```

__________________________________________________________________________________________________________________________________________________


###  Run Telegram Bot

```bash id="f4k1ls"
python TeligramBot.py
```

__________________________________________________________________________________________________________________________________________________


##  How It Works

```id="n9p3bc"
User uploads image / sends to bot
        ↓
Image converted to Base64
        ↓
LangGraph processes image
        ↓
Gemini analyzes image
        ↓
Detects if food or not
        ↓
Generates structured response
        ↓
User can ask follow-up questions
```

__________________________________________________________________________________________________________________________________________________


##  Example Use Cases

* Upload food → get recipe 
* Upload product → get description 
* Upload scene → get full analysis 
* Ask: "What are the calories?"
* Ask: "How to cook this?"

__________________________________________________________________________________________________________________________________________________


##  Important Notes

* Uses **Gemini Vision (multimodal AI)**
* Requires active internet connection
* API key must be valid
* Telegram bot needs to be running continuously

__________________________________________________________________________________________________________________________________________________


##  Future Improvements

*  Nutrition charts
*  Voice input support
*  Mobile-friendly UI
*  Export results as PDF
*  Secure API key handling

__________________________________________________________________________________________________________________________________________________


##  Acknowledgements

* LangChain
* LangGraph
* Google Generative AI
* Streamlit
* Telegram Bot API

__________________________________________________________________________________________________________________________________________________


##  Author

Harsh

