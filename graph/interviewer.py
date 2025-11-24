from typing import Dict, Any, List
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# ---------------------------------------------------------
# Configuration - UPDATED MODELS
# ---------------------------------------------------------
INTERVIEWER_CONFIG = {
    "model": "gemma2-9b-it",
    "temperature": 0.4,
    "max_tokens": 150,
    "timeout": 30
}

# Role-specific question banks
ROLE_QUESTIONS = {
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

# ---------------------------------------------------------
# Initialize Groq LLM with updated model
# ---------------------------------------------------------
interviewer_llm = ChatGroq(
    model=INTERVIEWER_CONFIG["model"],
    temperature=INTERVIEWER_CONFIG["temperature"],
    max_tokens=INTERVIEWER_CONFIG["max_tokens"],
    timeout=INTERVIEWER_CONFIG["timeout"]
)

# ---------------------------------------------------------
# Prompt Templates
# ---------------------------------------------------------
INTERVIEWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert technical interviewer for {role} positions at top tech companies.

INTERVIEW CONTEXT:
- Current Stage: {stage}
- Questions asked so far: {questions_count}
- Current question index: {current_index}

INTERVIEW STRATEGY:
1. Ask ONE clear, technical question at a time
2. Focus on different aspects of the role
3. Maintain professional but engaging tone
4. Avoid repetition

RESPONSE FORMAT:
- Return ONLY the next question
- No explanations or additional text
- Keep question concise (1-2 sentences max)"""),
])

# ---------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------
def determine_interview_stage(state: Dict[str, Any]) -> str:
    """Determine current interview stage based on progress"""
    questions_count = len(state.get("questions", []))
    
    if questions_count == 0:
        return "introduction"
    elif questions_count <= 2:
        return "technical_screening"
    elif questions_count <= 5:
        return "deep_dive"
    else:
        return "wrapping_up"

def get_next_main_question(state: Dict[str, Any]) -> str:
    """Get the next main question from the question bank"""
    role = state.get("role", "Software Engineer")
    questions_asked = len(state.get("questions", []))
    
    # Get questions for the role
    question_bank = ROLE_QUESTIONS.get(role, ROLE_QUESTIONS["Software Engineer"])
    
    # Return the next question in sequence, cycling if needed
    if questions_asked < len(question_bank):
        return question_bank[questions_asked]
    else:
        # If we've asked all questions, use fallbacks
        fallbacks = [
            "What are your strengths and areas for improvement?",
            "Where do you see yourself in 3-5 years?",
            "Why are you interested in this role and our company?",
            "Do you have any questions for me about the role?"
        ]
        return fallbacks[(questions_asked - len(question_bank)) % len(fallbacks)]

# ---------------------------------------------------------
# Main Interviewer Node
# ---------------------------------------------------------
def interviewer_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Interviewer node that generates main questions.
    """
    try:
        # Check if we should ask a main question or this is for follow-up
        is_follow_up = state.get("is_follow_up", False)
        
        if is_follow_up:
            # For follow-ups, we use a different function
            return state
            
        # Build context
        current_stage = determine_interview_stage(state)
        questions_count = len(state.get("questions", []))
        
        logger.info(f"Interview stage: {current_stage}, Questions count: {questions_count}")
        
        # Get the next main question
        next_question = get_next_main_question(state)
        
        # Update state
        state.setdefault("questions", []).append(next_question)
        state["stage"] = current_stage
        state["is_follow_up"] = False  # This is a main question
        
        # Track main questions count
        state.setdefault("metadata", {})["main_questions_count"] = len([q for q in state.get("questions", []) 
                                                                       if not state.get("is_follow_up", False)])
        
        logger.info(f"Generated main question: {next_question}")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in interviewer_node: {e}")
        # Fallback question
        fallback_question = "Can you tell me about your background and what interests you about this role?"
        state.setdefault("questions", []).append(fallback_question)
        state["is_follow_up"] = False
        return state

# ---------------------------------------------------------
# Follow-up Question Generator
# ---------------------------------------------------------
def generate_follow_up_question(state: Dict[str, Any], last_answer: str) -> str:
    """Generate a follow-up question based on the last answer"""
    try:
        follow_up_prompt = f"""
        The candidate just answered: "{last_answer}"
        
        Based on this answer, generate ONE concise follow-up question that:
        1. Probes deeper into any unclear points
        2. Asks for specific examples or details
        3. Tests understanding of related concepts
        
        Return ONLY the question:"""
        
        messages = [HumanMessage(content=follow_up_prompt)]
        response = interviewer_llm.invoke(messages)
        return response.content.strip()
    except Exception as e:
        logger.error(f"Error generating follow-up: {e}")
        return "Could you elaborate more on that point with a specific example?"

def follow_up_question_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node specifically for generating follow-up questions"""
    try:
        if not state.get("answers"):
            return state
            
        last_answer = state["answers"][-1]
        
        # Generate context-aware follow-up question
        follow_up_question = generate_follow_up_question(state, last_answer)
        
        if not follow_up_question or len(follow_up_question) < 10:
            # Fallback follow-up questions
            follow_up_questions = [
                "Could you elaborate more on that?",
                "Can you give me a specific example?",
                "What was the most challenging part of that?",
                "How would you approach this differently today?",
                "What did you learn from that experience?",
            ]
            import random
            follow_up_question = random.choice(follow_up_questions)
        
        # Add follow-up question to state
        state.setdefault("questions", []).append(follow_up_question)
        state["is_follow_up"] = True  # Mark as follow-up question
        
        logger.info(f"Generated follow-up question: {follow_up_question}")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in follow_up_question_node: {e}")
        return state

# ---------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------
def should_end_interview(state: Dict[str, Any]) -> bool:
    """Determine if interview should conclude"""
    questions = state.get("questions", [])
    main_questions_count = state.get("metadata", {}).get("main_questions_count", 0)
    
    # End after 6-8 main questions
    return main_questions_count >= 6 or len(questions) >= 10
