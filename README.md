# 🤖 MCP Query Engine

**AI-Powered SQL Analytics Platform** powered by Google Gemini and Model Context Protocol (MCP)

---

## 📋 Overview

The **MCP Query Engine** is an intelligent business intelligence platform that combines the power of Large Language Models with database analytics. It enables users to query databases using natural language and receive formatted insights with interactive visualizations.

### 🎯 Key Features

- **🗣️ Natural Language to SQL**: Ask questions in plain English (or Arabic), get accurate SQL queries
- **📊 Interactive Visualizations**: Auto-generated charts (bar, line, pie, scatter) using Plotly
- **💬 Multi-Conversation Chat**: Manage multiple analysis sessions with chat history
- **🔍 SQL Transparency**: View the executed SQL queries for full transparency
- **📥 Data Export**: Download query results as CSV files
- **🎨 Professional UI**: Clean, modern Streamlit interface with sidebar navigation
- **🌐 Multilingual Support**: Responds in the same language as your query

---

### Technology Stack

- **LLM**: Google Gemini 2.5 Pro (via LangChain)
- **Framework**: Streamlit for web interface
- **Protocol**: Model Context Protocol (MCP) for tool integration
- **Visualization**: Plotly for interactive charts
- **Database**: SQLite (extensible to other SQL databases)

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Google AI API Key ([Get one here](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd "MCP Query Engine"
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the root directory:

   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```

5. **Verify the setup** (Optional)
   ```bash
   python verify_system.py
   ```

---

## 💻 Usage

### Starting the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Features Walkthrough

1. **New Chat**: Click "➕ New Chat" to start a fresh conversation
2. **Chat History**: Access previous conversations from the sidebar
3. **Ask Questions**: Type your question in natural language
4. **View Results**:
   - See formatted answers with tables and highlights
   - View auto-generated charts
   - Expand to see the executed SQL
   - Download data as CSV
5. **Switch Conversations**: Click on any chat in the history to resume

---

## 🛠️ Configuration

### Database Setup

The project includes a sample `shop.db`. To use your own database:

1. Update `Config.DB_PATH` in `src/config.py`
2. Ensure the database is accessible
3. The agent will automatically discover the schema

## 📊 Sample Database Schema

The included `shop.db` contains:

- **products**: Product catalog with prices
- **orders**: Customer orders
- **order_items**: Line items for each order
- **customers**: Customer information

---

## 📦 Dependencies

```
mcp                      # Model Context Protocol
streamlit                # Web interface
langchain                # LLM orchestration
langchain-google-genai   # Google Gemini integration
pandas                   # Data manipulation
python-dotenv            # Environment configuration
plotly                   # Interactive charts
```
