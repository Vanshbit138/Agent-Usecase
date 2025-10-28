"""
Note service for business logic.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime
from typing import Optional
from models.note import Note
from core.exceptions import NoteNotFound
import logging

logger = logging.getLogger(__name__)


async def save_note(user_id: str, content: str, db: AsyncSession, 
                    account_id: Optional[str] = None, 
                    facility_id: Optional[str] = None) -> Note:
    """
    Save a note to the database.
    
    Args:
        user_id: The user identifier
        content: The note content
        db: Database session
        account_id: Optional account identifier
        facility_id: Optional facility identifier
        
    Returns:
        The created note
    """
    note = Note(
        user_id=user_id,
        content=content,
        account_id=account_id,
        facility_id=facility_id
    )
    
    db.add(note)
    await db.commit()
    await db.refresh(note)
    
    logger.info(f"Note saved: id={note.id}, user_id={user_id}")
    return note


async def get_note_by_id(note_id: int, db: AsyncSession) -> Note:
    """
    Fetch a note by ID.
    
    Args:
        note_id: The note identifier
        db: Database session
        
    Returns:
        Note object
        
    Raises:
        NoteNotFound: If note is not found
    """
    query = select(Note).where(Note.id == note_id)
    result = await db.execute(query)
    note = result.scalar_one_or_none()
    
    if note is None:
        logger.warning(f"Note not found: {note_id}")
        raise NoteNotFound(f"Note {note_id} not found")
    
    return note


async def get_notes_by_user(user_id: str, db: AsyncSession, 
                           limit: int = 10) -> list:
    """
    Fetch notes for a specific user.
    
    Args:
        user_id: The user identifier
        db: Database session
        limit: Maximum number of notes to return
        
    Returns:
        List of note dictionaries
    """
    query = select(Note).where(Note.user_id == user_id).order_by(desc(Note.created_at)).limit(limit)
    result = await db.execute(query)
    notes = result.scalars().all()
    
    return [
        {
            "id": note.id,
            "user_id": note.user_id,
            "content": note.content,
            "account_id": note.account_id,
            "facility_id": note.facility_id,
            "created_at": note.created_at,
            "updated_at": note.updated_at
        }
        for note in notes
    ]


async def get_notes_with_filters(user_id: Optional[str] = None,
                                account_id: Optional[str] = None,
                                facility_id: Optional[str] = None,
                                limit: int = 10,
                                db: AsyncSession = None) -> list:
    """
    Fetch notes with various filters.
    
    Args:
        user_id: Optional user identifier
        account_id: Optional account identifier
        facility_id: Optional facility identifier
        limit: Maximum number of notes to return
        db: Database session
        
    Returns:
        List of note dictionaries
    """
    query = select(Note)
    
    if user_id:
        query = query.where(Note.user_id == user_id)
    if account_id:
        query = query.where(Note.account_id == account_id)
    if facility_id:
        query = query.where(Note.facility_id == facility_id)
    
    query = query.order_by(desc(Note.created_at)).limit(limit)
    result = await db.execute(query)
    notes = result.scalars().all()
    
    return [
        {
            "id": note.id,
            "user_id": note.user_id,
            "content": note.content,
            "account_id": note.account_id,
            "facility_id": note.facility_id,
            "created_at": note.created_at,
            "updated_at": note.updated_at
        }
        for note in notes
    ]


async def update_note(note_id: int, content: str, db: AsyncSession) -> Note:
    """
    Update a note's content.
    
    Args:
        note_id: The note identifier
        content: The new note content
        db: Database session
        
    Returns:
        Updated note object
    """
    note = await get_note_by_id(note_id, db)
    note.content = content
    note.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(note)
    
    logger.info(f"Note updated: id={note_id}")
    return note


async def delete_note(note_id: int, db: AsyncSession) -> bool:
    """
    Delete a note.
    
    Args:
        note_id: The note identifier
        db: Database session
        
    Returns:
        True if successful
    """
    note = await get_note_by_id(note_id, db)
    await db.delete(note)
    await db.commit()
    
    logger.info(f"Note deleted: id={note_id}")
    return True

