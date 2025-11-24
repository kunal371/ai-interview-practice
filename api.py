from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
import uvicorn
import os
import sys

# Add the current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="AI Interview System API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501", "http://172.16.0.2:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InterviewStartRequest(BaseModel):
    role: str = "Software Engineer"

class AnswerRequest(BaseModel):
    answer: str
    session_id: str

# Store interview sessions in memory
interview_sessions = {}

def initialize_interview(role: str = "Software Engineer") -> Dict[str, Any]:
    """Initialize a new interview session"""
    return {
        "messages": [],
        "questions": [],
        "answers": [],
        "feedback": [],
        "role": role,
        "stage": "start",
        "is_follow_up": False,
        "metadata": {
            "started_at": "2024-01-01T00:00:00Z",
            "interview_id": f"int_{hash(role) % 10000}",
            "version": "5.0",
            "interactive_mode": True,
            "main_questions_count": 0
        }
    }

def get_next_main_question(role: str, questions_asked: int) -> str:
    """Get the next main question based on role and progress"""
    question_banks = {
        "Software Engineer": [
            "Tell me about your experience with system design and architecture.",
            "How do you approach debugging complex issues in production?",
            "Can you explain your experience with algorithms and data structures?",
            "Describe a challenging project you worked on and how you contributed.",
            "How do you ensure code quality and best practices in your work?",
            "What's your experience with testing and deployment processes?"
        ],
        "Data Scientist": [
            "Explain your experience with machine learning models and their applications.",
            "How do you handle data preprocessing and cleaning?",
            "Describe your approach to statistical analysis and hypothesis testing.",
            "What's your experience with data visualization tools and techniques?",
            "How do you validate and test your models?",
            "Tell me about a time you worked with large datasets."
        ],
        "Product Manager": [
            "How do you approach product strategy and roadmap planning?",
            "Describe your experience with user research and customer discovery.",
            "How do you prioritize features and manage product backlogs?",
            "What metrics do you track to measure product success?",
            "Tell me about a product launch you managed.",
            "How do you work with engineering and design teams?"
        ]
    }
    
    questions = question_banks.get(role, question_banks["Software Engineer"])
    
    if questions_asked < len(questions):
        return questions[questions_asked]
    else:
        return "Do you have any questions for me about the role or company?"

def generate_feedback(answer: str) -> str:
    """Generate simple feedback based on answer length and content"""
    word_count = len(answer.split())
    
    if word_count < 10:
        return """Clarity: 4/10
Technical Depth: 3/10
Completeness: 3/10
Relevance: 6/10
Overall Score: 4/10
Strengths: - Concise answer
Areas for Improvement: - Provide more detailed examples, - Add technical specifics
Final Feedback: Please elaborate more with specific examples and technical details."""
    
    elif word_count < 30:
        return """Clarity: 7/10
Technical Depth: 6/10
Completeness: 6/10
Relevance: 8/10
Overall Score: 7/10
Strengths: - Clear communication, - Relevant experience
Areas for Improvement: - Add more technical depth, - Provide specific metrics
Final Feedback: Good answer with clear communication, could benefit from more technical specifics."""
    
    else:
        return """Clarity: 9/10
Technical Depth: 8/10
Completeness: 9/10
Relevance: 9/10
Overall Score: 9/10
Strengths: - Detailed response, - Excellent examples, - Strong technical depth
Areas for Improvement: - Consider edge cases
Final Feedback: Excellent detailed answer demonstrating strong technical knowledge."""

@app.get("/")
async def root():
    return {"message": "AI Interview System API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running"}

@app.post("/start-interview")
async def start_interview(request: InterviewStartRequest):
    """Start a new interview session"""
    try:
        print(f"🎯 Starting interview for role: {request.role}")
        
        # Initialize interview state
        initial_state = initialize_interview(request.role)
        session_id = f"session_{len(interview_sessions) + 1}"
        
        # Get first question
        first_question = get_next_main_question(request.role, 0)
        initial_state["questions"].append(first_question)
        initial_state["metadata"]["main_questions_count"] = 1
        
        # Store initial state
        interview_sessions[session_id] = initial_state
        
        return {
            "session_id": session_id,
            "question": first_question,
            "state": initial_state,
            "message": "Interview started successfully"
        }
        
    except Exception as e:
        print(f"❌ Error starting interview: {e}")
        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")

@app.post("/submit-answer")
async def submit_answer(request: AnswerRequest):
    """Submit an answer and get next question/feedback"""
    try:
        print(f"📥 Received answer for session: {request.session_id}")
        
        if request.session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        current_state = interview_sessions[request.session_id]
        
        # Add answer to state
        current_state["answers"].append(request.answer)
        
        # Generate feedback
        feedback = generate_feedback(request.answer)
        current_state["feedback"].append(feedback)
        
        # Determine if we should ask another question or end
        main_questions_count = current_state["metadata"]["main_questions_count"]
        total_questions = len(current_state["questions"])
        
        # End after 4-6 main questions
        if main_questions_count >= 4:
            current_state["metadata"]["interview_completed"] = True
            next_question = ""
        else:
            # Get next question
            next_question = get_next_main_question(
                current_state["role"], 
                main_questions_count
            )
            current_state["questions"].append(next_question)
            current_state["metadata"]["main_questions_count"] += 1
        
        # Update session
        interview_sessions[request.session_id] = current_state
        
        return {
            "session_id": request.session_id,
            "question": next_question,
            "state": current_state,
            "interview_completed": current_state["metadata"].get("interview_completed", False)
        }
        
    except Exception as e:
        print(f"❌ Error processing answer: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing answer: {str(e)}")

@app.get("/interview-state/{session_id}")
async def get_interview_state(session_id: str):
    """Get current interview state"""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = interview_sessions[session_id]
    return state

@app.delete("/end-interview/{session_id}")
async def end_interview(session_id: str):
    """End an interview session"""
    if session_id in interview_sessions:
        del interview_sessions[session_id]
        return {"message": "Interview session ended"}
    else:
        raise HTTPException(status_code=404, detail="Session not found")

if __name__ == "__main__":
    print("🚀 Starting AI Interview API...")
    uvicorn.run(
        "api:app",
        host="0.0.0.0", 
        port=8000,
        reload=True,
        access_log=True
    )