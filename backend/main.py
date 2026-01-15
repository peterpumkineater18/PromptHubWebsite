# backend/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json
from datetime import datetime
from database import get_db_connection, init_database

app = FastAPI(title="PromptHub API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Vite ports
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_database()

# Request/Response models
class PromptCreate(BaseModel):
    title: str = "Untitled Prompt"
    content: str
    category: Optional[str] = None
    tags: Optional[str] = None

class PromptResponse(BaseModel):
    id: int
    title: str
    content: str
    category: Optional[str]
    tags: Optional[str]
    created_at: str

# Save prompt endpoint
@app.post("/api/prompts", response_model=PromptResponse)
async def save_prompt(prompt: PromptCreate):
    """Save a prompt to database"""
    connection = get_db_connection()
    if not connection:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        cursor = connection.cursor()
        
        # Insert prompt
        query = """
            INSERT INTO prompts (title, content, category, tags)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (prompt.title, prompt.content, prompt.category, prompt.tags))
        connection.commit()
        
        # Get the inserted ID
        prompt_id = cursor.lastrowid
        
        # Fetch the created prompt
        cursor.execute("SELECT * FROM prompts WHERE id = %s", (prompt_id,))
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if result:
            return {
                "id": result[0],
                "title": result[1],
                "content": result[2],
                "category": result[3],
                "tags": result[4],
                "created_at": result[5].isoformat() if result[5] else datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save prompt")
            
    except Exception as e:
        connection.close()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# Get all prompts
@app.get("/api/prompts")
async def get_prompts():
    """Get all saved prompts"""
    connection = get_db_connection()
    if not connection:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM prompts ORDER BY created_at DESC")
        prompts = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        # Convert datetime objects to strings
        for prompt in prompts:
            if 'created_at' in prompt and prompt['created_at']:
                prompt['created_at'] = prompt['created_at'].isoformat()
        
        return {"prompts": prompts}
        
    except Exception as e:
        connection.close()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# Health check
@app.get("/")
async def root():
    return {"message": "PromptHub API is running!"}

# Database check
@app.get("/api/health")
async def health_check():
    connection = get_db_connection()
    if connection:
        connection.close()
        return {"status": "healthy", "database": "connected"}
    else:
        return {"status": "unhealthy", "database": "disconnected"}