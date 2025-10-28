"""
Langraph agent for conversation management and tool invocation.
"""
from typing import TypedDict, Annotated, Literal, List
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from core.config import settings
import logging
import re

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State for the conversation agent."""
    messages: Annotated[List, "messages"]
    session_id: str
    context: dict  # Store context like current account, facility, etc.


class ConversationAgent:
    """Manages conversation flow using Langraph."""
    
    def __init__(self, db_session=None):
        """Initialize the agent."""
        self.db_session = db_session
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.7,
            api_key=settings.OPENAI_API_KEY
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the Langraph state graph."""
        graph = StateGraph(AgentState)
        
        # Add nodes
        graph.add_node("agent", self._agent_node)
        graph.add_node("tools", self._tools_node)
        
        # Set entry point
        graph.set_entry_point("agent")
        
        # Add edges
        graph.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "tools": "tools",
                "end": END
            }
        )
        
        graph.add_edge("tools", "agent")
        
        return graph.compile()
    
    async def _agent_node(self, state: AgentState) -> AgentState:
        """Process messages through the LLM."""
        messages = state["messages"]
        
        # Create prompt with context
        prompt = self._create_contextual_prompt(state)
        
        # Get response from LLM
        response = self.llm.invoke([HumanMessage(content=prompt)] + messages)
        
        state["messages"].append(AIMessage(content=response.content))
        return state
    
    def _create_contextual_prompt(self, state: AgentState) -> str:
        """Create a contextual prompt based on current state."""
        context = state.get("context", {})
        prompt = """
You are a helpful assistant for managing accounts, facilities, and notes.
You can:
1. Fetch account details by account ID
2. Fetch facility details by facility ID or name
3. Save notes
4. Fetch saved notes

Available tools:
- fetch_account: Get account information by ID
- fetch_facility: Get facility information by ID or name
- save_note: Save a note for the user
- fetch_notes: Retrieve user's notes

"""
        
        # Add context if available
        if context.get("account_id"):
            prompt += f"\nCurrent context: Account ID = {context['account_id']}\n"
        
        if context.get("facility_id"):
            prompt += f"Current context: Facility ID = {context['facility_id']}\n"
        
        return prompt
    
    def _should_continue(self, state: AgentState) -> Literal["tools", "end"]:
        """Determine if we should continue to tools or end."""
        # Don't invoke tools multiple times
        if state.get("last_tool"):
            return "end"
        
        last_message = state["messages"][-1]
        
        # Only invoke tools for user messages (not AI messages)
        if not isinstance(last_message, HumanMessage):
            return "end"
        
        # Check if the message contains tool invocation keywords
        content = last_message.content.lower()
        
        tool_keywords = {
            "fetch_account": ["account", "account details"],
            "fetch_facility": ["facility", "facility details", "license"],
            "save_note": ["save", "note", "remember"],
            "fetch_notes": ["notes", "my notes", "saved notes"]
        }
        
        # Determine which tool to invoke
        for tool_name, keywords in tool_keywords.items():
            if any(keyword in content for keyword in keywords):
                state["last_tool"] = tool_name
                return "tools"
        
        return "end"
    
    async def _tools_node(self, state: AgentState) -> AgentState:
        """Execute tools based on user request."""
        tool_name = state.get("last_tool")
        messages = state["messages"]
        
        if not tool_name:
            return state
        
        # Extract parameters from messages
        last_user_message = next((msg for msg in reversed(messages) if isinstance(msg, HumanMessage)), None)
        if not last_user_message:
            return state
        
        # Execute the appropriate tool
        try:
            result = await self._execute_tool(tool_name, last_user_message.content, state)
            state["messages"].append(AIMessage(content=result))
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            state["messages"].append(AIMessage(content=f"Error: {str(e)}"))
        
        # Remove last_tool from state before returning
        state.pop("last_tool", None)
        
        return state
    
    async def _execute_tool(self, tool_name: str, user_message: str, state: AgentState) -> str:
        """Execute a tool and return the result."""
        from services.account_service import get_account_with_facilities
        from services.facility_service import get_facility_by_id, search_facilities_by_name
        from services.note_service import save_note, get_notes_by_user
        
        # Extract IDs from user message
        def extract_id(text: str, prefix: str = "ID") -> str:
            # Simple extraction - can be enhanced
            pattern = rf'{prefix}[:\s]*([A-Z0-9]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            return match.group(1) if match else None
        
        if tool_name == "fetch_account":
            account_id = extract_id(user_message, "account") or state["context"].get("account_id")
            if not account_id:
                return "Please provide an account ID or specify which account you're asking about."
            
            try:
                result = await get_account_with_facilities(account_id, self.db_session)
                state["context"]["account_id"] = account_id
                return f"Account Details: {result}"
            except Exception as e:
                return f"Error fetching account: {str(e)}"
        
        elif tool_name == "fetch_facility":
            facility_name = None
            facility_id = extract_id(user_message, "facility")
            
            if not facility_id:
                # Try to extract facility name
                # Look for words like "Diamond Facility", "Golden Hospital", etc.
                words = user_message.split()
                for i, word in enumerate(words):
                    if "facility" in word.lower():
                        # Get the word before "facility"
                        if i > 0:
                            facility_name = words[i-1]
                        break
                    if i > 0 and "hospital" in word.lower():
                        facility_name = words[i-1]
                        break
                    if i > 0 and "clinic" in word.lower():
                        facility_name = words[i-1]
                        break
            
            if not facility_name and not facility_id:
                return "Please provide a facility ID or name."
            
            try:
                if facility_id:
                    result = await get_facility_by_id(facility_id, self.db_session)
                    return f"Facility Details: ID={result.facility_id}, Name={result.name}, Status={result.status}, License={result.medical_license}"
                else:
                    facilities = await search_facilities_by_name(facility_name, self.db_session)
                    if facilities:
                        state["context"]["facility_id"] = facilities[0]["facility_id"]
                        return f"Found facility: {facilities[0]}"
                    else:
                        return f"No facility found with name '{facility_name}'"
            except Exception as e:
                return f"Error fetching facility: {str(e)}"
        
        elif tool_name == "save_note":
            # Extract note content
            content = user_message.replace("save", "").replace("note", "").strip()
            if not content:
                return "Please provide the note content to save."
            
            user_id = state["context"].get("user_id", "default_user")
            account_id = state["context"].get("account_id")
            facility_id = state["context"].get("facility_id")
            
            try:
                note = await save_note(user_id, content, self.db_session, account_id, facility_id)
                return f"Note saved successfully with ID: {note.id}"
            except Exception as e:
                return f"Error saving note: {str(e)}"
        
        elif tool_name == "fetch_notes":
            user_id = state["context"].get("user_id", "default_user")
            
            try:
                notes = await get_notes_by_user(user_id, self.db_session)
                if notes:
                    return f"Your notes: {notes}"
                else:
                    return "You have no saved notes."
            except Exception as e:
                return f"Error fetching notes: {str(e)}"
        
        return "Unknown tool requested."
    
    async def chat(self, message: str, session_id: str, user_id: str, context: dict = None) -> str:
        """
        Process a chat message and return the agent's response.
        
        Args:
            message: The user's message
            session_id: Session identifier
            user_id: User identifier
            context: Optional context dictionary
            
        Returns:
            The agent's response
        """
        state = {
            "messages": [HumanMessage(content=message)],
            "session_id": session_id,
            "context": context or {"user_id": user_id}
        }
        
        result = await self.graph.ainvoke(state)
        
        # Return the last AI message
        ai_messages = [msg for msg in result["messages"] if isinstance(msg, AIMessage)]
        return ai_messages[-1].content if ai_messages else "I'm sorry, I couldn't generate a response."

