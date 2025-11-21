import streamlit as st
import asyncio
import plotly.graph_objects as go
from langchain_core.messages import HumanMessage, SystemMessage
from src.config import Config
from src.agent import Agent
import uuid
from datetime import datetime

# Validate Config
try:
    Config.validate()
except Exception as e:
    st.error(f"Configuration Error: {e}")
    st.stop()

# Page Config
st.set_page_config(page_title="MCP-Integrated Query Engine", page_icon="🤖", layout="centered")

# Initialize Session State for Conversations
if "conversations" not in st.session_state:
    st.session_state.conversations = []
    # Create first conversation
    st.session_state.conversations.append({
        "id": str(uuid.uuid4()),
        "title": "New Chat",
        "messages": [],
        "created_at": datetime.now()
    })

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = st.session_state.conversations[0]["id"]

# Helper Functions
def get_active_conversation():
    for conv in st.session_state.conversations:
        if conv["id"] == st.session_state.active_conversation_id:
            return conv
    return st.session_state.conversations[0]

def create_new_conversation():
    new_conv = {
        "id": str(uuid.uuid4()),
        "title": "New Chat",
        "messages": [],
        "created_at": datetime.now()
    }
    st.session_state.conversations.insert(0, new_conv)
    st.session_state.active_conversation_id = new_conv["id"]

def switch_conversation(conv_id):
    st.session_state.active_conversation_id = conv_id

def delete_conversation(conv_id):
    st.session_state.conversations = [c for c in st.session_state.conversations if c["id"] != conv_id]
    if len(st.session_state.conversations) == 0:
        create_new_conversation()
    else:
        st.session_state.active_conversation_id = st.session_state.conversations[0]["id"]

def update_conversation_title(conv_id, first_message):
    for conv in st.session_state.conversations:
        if conv["id"] == conv_id and conv["title"] == "New Chat":
            # Use first 30 chars of first message as title
            conv["title"] = first_message[:30] + "..." if len(first_message) > 30 else first_message
            break

# --- SIDEBAR: Chat History ---
with st.sidebar:
    st.title(" MCP Query Engine")
    
    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        create_new_conversation()
        st.rerun()
    
    st.markdown("---")
    st.subheader("💬 Chat History")
    
    active_conv = get_active_conversation()
    
    for conv in st.session_state.conversations:
        is_active = conv["id"] == st.session_state.active_conversation_id
        col1, col2 = st.columns([4, 1])
        
        with col1:
            if st.button(
                f"{'🔵' if is_active else '⚪'} {conv['title']}", 
                key=f"conv_{conv['id']}",
                use_container_width=True,
                disabled=is_active
            ):
                switch_conversation(conv["id"])
                st.rerun()
        
        with col2:
            if len(st.session_state.conversations) > 1:
                if st.button("🗑️", key=f"del_{conv['id']}"):
                    delete_conversation(conv["id"])
                    st.rerun()

# --- MAIN AREA ---
st.title(" MCP-Integrated Query Engine")
st.caption("AI-Powered SQL Analytics | Gemini 2.5 + Model Context Protocol")

# Get current conversation messages
current_messages = active_conv["messages"]

# Display Chat History
for message in current_messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(message.content)
    elif isinstance(message, SystemMessage):
         with st.chat_message("assistant"):
            st.markdown(message.content)

# Initialize Agent
agent = Agent()

# User Input
if prompt := st.chat_input("Ask about your sales data..."):
    # Update title if first message
    if len(current_messages) == 0:
        update_conversation_title(active_conv["id"], prompt)
    
    # Display User Message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Run Agent
    with st.chat_message("assistant"):
        response_text = ""
        # Reset temporary state
        if "chart_data" not in st.session_state:
            st.session_state.chart_data = None
        st.session_state.chart_data = None
        st.session_state.executed_sql = None
        st.session_state.query_results = None
        
        with st.status("Analyzing data...", expanded=True) as status:
            try:
                response_text = asyncio.run(agent.run(prompt, current_messages))
                status.update(label="Analysis Complete!", state="complete", expanded=False)
            except Exception as e:
                status.update(label="Error", state="error")
                st.error(f"An error occurred: {e}")
                st.stop()

        # 1. Show SQL (Transparency)
        if st.session_state.get("executed_sql"):
            with st.expander("🛠️ View Executed SQL"):
                st.code(st.session_state.executed_sql, language="sql")

        # 2. Render Chart (Plotly)
        if st.session_state.chart_data:
            chart_info = st.session_state.chart_data
            st.caption(f"📊 {chart_info['title']}")
            
            data = chart_info["data"]
            labels = data["labels"]
            values = data["values"]
            chart_type = chart_info["type"]
            
            fig = None
            if chart_type == "bar":
                fig = go.Figure(data=[go.Bar(x=labels, y=values)])
            elif chart_type == "line":
                fig = go.Figure(data=[go.Scatter(x=labels, y=values, mode='lines+markers')])
            elif chart_type == "pie":
                fig = go.Figure(data=[go.Pie(labels=labels, values=values)])
            elif chart_type == "scatter":
                fig = go.Figure(data=[go.Scatter(x=labels, y=values, mode='markers')])
            
            if fig:
                fig.update_layout(title=chart_info['title'])
                st.plotly_chart(fig, use_container_width=True)

        # 3. Render Text Response
        if response_text:
            st.markdown(response_text)
            
            # 4. Data Export (CSV)
            if st.session_state.get("query_results"):
                import pandas as pd
                import json
                try:
                    results_data = json.loads(st.session_state.query_results)
                    if isinstance(results_data, list) and len(results_data) > 0:
                        df = pd.DataFrame(results_data)
                        csv = df.to_csv(index=False).encode('utf-8')
                        
                        st.download_button(
                            label="📥 Download Data as CSV",
                            data=csv,
                            file_name="query_results.csv",
                            mime="text/csv",
                        )
                except Exception as e:
                    pass

            # Update Conversation Messages
            current_messages.append(HumanMessage(content=prompt))
            current_messages.append(SystemMessage(content=response_text))

# --- Suggested Questions ---
if len(current_messages) == 0:
    st.markdown("### 💡 Suggested Questions")
    st.info("Try asking: 'Show me top selling products', 'Visualize sales by category', or 'What is the total revenue?'")