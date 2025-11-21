import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, ToolMessage, SystemMessage
from langchain_core.tools import tool
from src.mcp_client import MCPClient
from src.config import Config

from typing import List, Any

class Agent:
    def __init__(self):
        self.mcp_client = MCPClient()
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)

    async def run(self, user_input, chat_history):
        # Initialize MCP Tools
        mcp_tools = await self.mcp_client.get_tools()
        
        # Define Visualization Tool
        @tool
        async def plot_chart(chart_type: str, labels: List[str], values: List[float], title: str) -> str:
            """
            Generates an interactive chart. Use this when the user asks to 'visualize', 'plot', or 'compare' data.
            args:
                chart_type: 'bar' or 'line' or 'pie' or 'scatter'
                labels: List of names/categories (x-axis)
                values: List of numbers (y-axis)
                title: Title of the chart
            """
            # Store data in session state to be rendered by the UI
            st.session_state.chart_data = {
                "type": chart_type,
                "data": {"labels": labels, "values": values},
                "title": title,
                "library": "plotly" # Indicator for the UI to use Plotly
            }
            return "Chart generated successfully. The user will see it now."

        all_tools = mcp_tools + [plot_chart]
        llm_with_tools = self.llm.bind_tools(all_tools)

        # System Prompt
        stylist_instructions = """
        You are a professional Business Intelligence Analyst.
        Your Goal: Answer the user's question accurately based on the database.
        
        ### STRICT FORMATTING RULES:
        1. **Tables**: If the answer involves a list or data rows, YOU MUST format it as a Markdown Table.
        2. **Highlights**: Bold important numbers (e.g., **$500**).
        3. **Currency**: Always use '$' for currency.
        4. **Structure**: Start with a summary, show the table, end with an insight.
        5. **Language**: Respond in the SAME language as the user.
        
        ALWAYS check `get_database_schema` first.
        """

        messages = [SystemMessage(content=stylist_instructions)]
        # Add history (simplified for now, can be expanded)
        # messages.extend(chat_history) 
        messages.append(HumanMessage(content=user_input))

        # Execution Loop
        ai_msg = await llm_with_tools.ainvoke(messages)
        messages.append(ai_msg)

        while ai_msg.tool_calls:
            for tool_call in ai_msg.tool_calls:
                # Map tools manually since we have a mix of MCP and local tools
                tool_map = {t.name: t for t in all_tools}
                selected_tool = tool_map.get(tool_call["name"])
                
                if selected_tool:
                    tool_output = await selected_tool.ainvoke(tool_call["args"])
                    
                    # Capture SQL and Data for UI
                    if tool_call["name"] == "query_database":
                        st.session_state.executed_sql = tool_call["args"].get("sql_query")
                        st.session_state.query_results = tool_output # This is a JSON string

                    messages.append(ToolMessage(content=str(tool_output), tool_call_id=tool_call["id"]))
            
            ai_msg = await llm_with_tools.ainvoke(messages)
            messages.append(ai_msg)

        # Handle content
        content = ai_msg.content
        if isinstance(content, list):
            return "".join([block.get("text", "") for block in content if isinstance(block, dict)])
        
        return str(content)
