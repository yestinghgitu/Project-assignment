import aiosqlite
import json
import os
from typing import List, Optional
from src.models.domain import ChatMessage, ChatSession

DB_PATH = "valura_ai.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                history TEXT NOT NULL
            )
        """)
        await db.commit()

async def save_session(session: ChatSession):
    async with aiosqlite.connect(DB_PATH) as db:
        history_json = json.dumps([m.model_dump() for m in session.history])
        await db.execute("""
            INSERT INTO sessions (session_id, user_id, history)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET history=excluded.history
        """, (session.session_id, session.user_id, history_json))
        await db.commit()

async def get_session(session_id: str) -> Optional[ChatSession]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id, history FROM sessions WHERE session_id = ?", (session_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                user_id, history_json = row
                history_data = json.loads(history_json)
                history = [ChatMessage(**m) for m in history_data]
                return ChatSession(session_id=session_id, user_id=user_id, history=history)
    return None

async def delete_session(session_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        await db.commit()
