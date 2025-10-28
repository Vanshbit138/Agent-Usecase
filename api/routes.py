"""
API routes for the application.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from pydantic import BaseModel
from database.postgres import get_db
from services.note_service import save_note as save_note_service, get_notes_with_filters
from services.account_service import get_account_with_facilities, get_account_by_id
from services.facility_service import get_facility_by_id, search_facilities_by_name
from agents.langraph_agent import ConversationAgent
from core.exceptions import handle_exception
import logging

logger = logging.getLogger(__name__)

# Create routers
chat_router = APIRouter()
notes_router = APIRouter()


# Request/Response models
class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str
    session_id: str
    user_id: str
    account_id: Optional[str] = None
    facility_id: Optional[str] = None


class StructuredData(BaseModel):
    """Structured data for card rendering."""
    intent: Optional[str] = None
    entities: Optional[dict] = None
    action: Optional[str] = None
    data: Optional[dict] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    natural_language: str
    structured_data: Optional[StructuredData] = None
    card_key: Optional[str] = None
    session_id: str


class NoteCreateRequest(BaseModel):
    """Request model for creating a note."""
    user_id: str
    content: str
    account_id: Optional[str] = None
    facility_id: Optional[str] = None


class NoteResponse(BaseModel):
    """Response model for note."""
    id: int
    user_id: str
    content: str
    account_id: Optional[str] = None
    facility_id: Optional[str] = None


@chat_router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Chat endpoint for conversing with the agent.
    
    Args:
        request: Chat request containing message, session_id, user_id, account_id, facility_id
        db: Database session
        
    Returns:
        Agent's response with natural language, structured data, and card_key
    """
    try:
        # Initialize context with optional account_id and facility_id
        context = {
            "user_id": request.user_id,
            "account_id": request.account_id,
            "facility_id": request.facility_id
        }
        
        agent = ConversationAgent(db_session=db)
        response = await agent.chat(
            message=request.message,
            session_id=request.session_id,
            user_id=request.user_id,
            context=context
        )
        
        # Parse response to extract structured data
        structured_data = agent.parse_response(response)
        card_key = agent.determine_card_key(structured_data)
        
        logger.info(f"Chat processed: session={request.session_id}, user={request.user_id}")
        
        return ChatResponse(
            natural_language=response,
            structured_data=structured_data,
            card_key=card_key,
            session_id=request.session_id
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise handle_exception(e)


@chat_router.get("/account/{account_id}")
async def get_account(account_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get account details by account ID.
    
    Args:
        account_id: The account identifier
        db: Database session
        
    Returns:
        Account details with facilities
    """
    try:
        result = await get_account_with_facilities(account_id, db)
        return result
    except Exception as e:
        logger.error(f"Error fetching account: {e}")
        raise handle_exception(e)


@chat_router.get("/facility/{facility_id}")
async def get_facility(facility_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get facility details by facility ID.
    
    Args:
        facility_id: The facility identifier
        db: Database session
        
    Returns:
        Facility details
    """
    try:
        facility = await get_facility_by_id(facility_id, db)
        return {
            "facility_id": facility.facility_id,
            "name": facility.name,
            "status": facility.status,
            "medical_license": facility.medical_license,
            "license_status": facility.license_status,
            "account_id": facility.account_id
        }
    except Exception as e:
        logger.error(f"Error fetching facility: {e}")
        raise handle_exception(e)


@chat_router.get("/facilities/search")
async def search_facilities(
    name: str = Query(..., description="Facility name to search for"),
    db: AsyncSession = Depends(get_db)
):
    """
    Search facilities by name.
    
    Args:
        name: Facility name to search
        db: Database session
        
    Returns:
        List of matching facilities
    """
    try:
        facilities = await search_facilities_by_name(name, db)
        return {"facilities": facilities}
    except Exception as e:
        logger.error(f"Error searching facilities: {e}")
        raise handle_exception(e)


@notes_router.post("/notes", response_model=NoteResponse)
async def save_note_endpoint(
    request: NoteCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Save a note.
    
    Args:
        request: Note creation request
        db: Database session
        
    Returns:
        Created note
    """
    try:
        note = await save_note_service(
            user_id=request.user_id,
            content=request.content,
            db=db,
            account_id=request.account_id,
            facility_id=request.facility_id
        )
        
        logger.info(f"Note saved: id={note.id}, user={request.user_id}")
        
        return NoteResponse(
            id=note.id,
            user_id=note.user_id,
            content=note.content,
            account_id=note.account_id,
            facility_id=note.facility_id
        )
    
    except Exception as e:
        logger.error(f"Error saving note: {e}")
        raise handle_exception(e)


@notes_router.get("/notes")
async def fetch_notes(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    account_id: Optional[str] = Query(None, description="Filter by account ID"),
    facility_id: Optional[str] = Query(None, description="Filter by facility ID"),
    limit: int = Query(10, description="Maximum number of notes to return"),
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch notes with optional filters.
    
    Args:
        user_id: Optional user ID filter
        account_id: Optional account ID filter
        facility_id: Optional facility ID filter
        limit: Maximum number of notes to return
        db: Database session
        
    Returns:
        List of notes
    """
    try:
        notes = await get_notes_with_filters(
            user_id=user_id,
            account_id=account_id,
            facility_id=facility_id,
            limit=limit,
            db=db
        )
        
        return {"notes": notes, "count": len(notes)}
    
    except Exception as e:
        logger.error(f"Error fetching notes: {e}")
        raise handle_exception(e)


@notes_router.get("/notes/{note_id}")
async def get_note(
    note_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific note by ID.
    
    Args:
        note_id: The note identifier
        db: Database session
        
    Returns:
        Note details
    """
    try:
        from services.note_service import get_note_by_id
        note = await get_note_by_id(note_id, db)
        
        return NoteResponse(
            id=note.id,
            user_id=note.user_id,
            content=note.content,
            account_id=note.account_id,
            facility_id=note.facility_id
        )
    
    except Exception as e:
        logger.error(f"Error fetching note: {e}")
        raise handle_exception(e)

