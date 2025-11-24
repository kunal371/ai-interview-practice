from typing import TypedDict, List, Optional, Dict, Any

class InterviewState(TypedDict):
    """State for the interview graph."""
    messages: List[Dict[str, Any]]
    questions: List[str]
    answers: List[str] 
    feedback: List[str]
    role: str
    stage: str
    is_follow_up: bool
    metadata: Dict[str, Any]
    