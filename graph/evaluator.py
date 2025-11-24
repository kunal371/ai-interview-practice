from typing import Dict, Any, List, Tuple, Optional
import os
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage
import logging

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------
EVALUATOR_CONFIG = {
    "model": "llama-3.1-8b-instant",
    "temperature": 0.1,
    "max_tokens": 300,
    "timeout": 30
}

# Evaluation criteria
EVALUATION_CRITERIA = {
    "clarity": {
        "weight": 0.3,
        "description": "How clearly and concisely the answer is communicated"
    },
    "technical_depth": {
        "weight": 0.4,
        "description": "Technical accuracy and depth of knowledge demonstrated"
    },
    "completeness": {
        "weight": 0.2,
        "description": "How thoroughly the question was addressed"
    },
    "relevance": {
        "weight": 0.1,
        "description": "How relevant the answer is to the question asked"
    }
}

# ---------------------------------------------------------
# Initialize Groq Evaluator Model
# ---------------------------------------------------------
evaluator_llm = ChatGroq(
    model=EVALUATOR_CONFIG["model"],
    temperature=EVALUATOR_CONFIG["temperature"],
    max_tokens=EVALUATOR_CONFIG["max_tokens"],
    timeout=EVALUATOR_CONFIG["timeout"]
)

# ---------------------------------------------------------
# Enhanced Prompt Templates
# ---------------------------------------------------------
EVALUATOR_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert technical interview evaluator.

EVALUATION CRITERIA (Score 1-10 for each):
1. CLARITY: How clearly is the answer communicated?
2. TECHNICAL DEPTH: How deep and accurate is the technical knowledge?
3. COMPLETENESS: How thoroughly is the question addressed?
4. RELEVANCE: How relevant is the answer to the question?

SCORING GUIDELINES:
- 9-10: Excellent (exceeds expectations)
- 7-8: Good (meets expectations)  
- 5-6: Average (needs improvement)
- 1-4: Poor (significant gaps)

RESPONSE FORMAT - STRICTLY FOLLOW THIS STRUCTURE:
Clarity: X/10
Technical Depth: X/10
Completeness: X/10
Relevance: X/10
Overall Score: X/10
Strengths: [2-3 bullet points of what was done well]
Areas for Improvement: [2-3 specific, actionable suggestions]
Final Feedback: [One concise summary sentence]"""),
])

# ---------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------
def parse_evaluation_response(response_text: str) -> Dict[str, Any]:
    """Parse the LLM response into structured evaluation data"""
    try:
        scores = {}
        strengths = []
        improvements = []
        final_feedback = ""
        
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Parse scores
            if line.startswith(('Clarity:', 'Technical Depth:', 'Completeness:', 'Relevance:', 'Overall Score:')):
                parts = line.split(':')
                if len(parts) == 2:
                    key = parts[0].strip().lower().replace(' ', '_')
                    value_part = parts[1].strip()
                    # Extract numeric score
                    score_match = re.search(r'(\d+)/10', value_part)
                    if score_match:
                        scores[key] = int(score_match.group(1))
            
            # Parse strengths
            elif line.startswith('Strengths:'):
                continue
            elif line.startswith('-') and 'Strengths:' in response_text:
                # Extract strengths section
                strengths_section = response_text.split('Strengths:')[1].split('Areas for Improvement:')[0] if 'Areas for Improvement:' in response_text else response_text.split('Strengths:')[1]
                if line[1:].strip() in strengths_section:
                    strengths.append(line[1:].strip())
            
            # Parse improvements
            elif line.startswith('Areas for Improvement:'):
                continue
            elif line.startswith('-') and 'Areas for Improvement:' in response_text:
                improvements_section = response_text.split('Areas for Improvement:')[1].split('Final Feedback:')[0] if 'Final Feedback:' in response_text else response_text.split('Areas for Improvement:')[1]
                if line[1:].strip() in improvements_section:
                    improvements.append(line[1:].strip())
            
            # Parse final feedback
            elif line.startswith('Final Feedback:'):
                final_feedback = line.replace('Final Feedback:', '').strip()
        
        # Calculate weighted overall score if not provided
        if 'overall_score' not in scores and scores:
            weights = [EVALUATION_CRITERIA[criteria]['weight'] for criteria in ['clarity', 'technical_depth', 'completeness', 'relevance'] if criteria in scores]
            values = [scores[criteria] for criteria in ['clarity', 'technical_depth', 'completeness', 'relevance'] if criteria in scores]
            if weights and values:
                scores['overall_score'] = round(sum(w * v for w, v in zip(weights, values)) / sum(weights))
        
        return {
            "scores": scores,
            "strengths": strengths if strengths else ["Good communication", "Relevant experience"],
            "improvements": improvements if improvements else ["Provide more specific examples", "Structure answers more clearly"],
            "final_feedback": final_feedback if final_feedback else "Solid answer with room for improvement"
        }
    
    except Exception as e:
        logger.error(f"Error parsing evaluation response: {e}")
        return get_fallback_evaluation()

def get_fallback_evaluation() -> Dict[str, Any]:
    """Provide fallback evaluation when parsing fails"""
    return {
        "scores": {
            "clarity": 6,
            "technical_depth": 6,
            "completeness": 6,
            "relevance": 7,
            "overall_score": 6
        },
        "strengths": ["Clear communication", "Relevant experience"],
        "improvements": ["Provide more specific examples", "Add more technical depth"],
        "final_feedback": "Good foundation, focus on adding more specific technical details"
    }

def calculate_overall_progress(state: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate overall interview progress and metrics"""
    questions = state.get("questions", [])
    answers = state.get("answers", [])
    feedback = state.get("feedback", [])
    
    if not feedback:
        return {"overall_score": 0, "completion": 0, "trend": "neutral"}
    
    # Extract scores from feedback
    scores = []
    for fb in feedback:
        try:
            parsed = parse_evaluation_response(fb)
            scores.append(parsed["scores"].get("overall_score", 6))
        except:
            scores.append(6)  # Default score if parsing fails
    
    avg_score = sum(scores) / len(scores) if scores else 0
    completion = (len(answers) / len(questions)) * 100 if questions else 0
    
    # Determine trend
    if len(scores) >= 2:
        trend = "improving" if scores[-1] > scores[0] else "declining" if scores[-1] < scores[0] else "stable"
    else:
        trend = "neutral"
    
    return {
        "overall_score": round(avg_score, 1),
        "completion": round(completion, 1),
        "trend": trend,
        "total_evaluations": len(feedback)
    }

# ---------------------------------------------------------
# Main Evaluator Node - FIXED VERSION
# ---------------------------------------------------------
def evaluator_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Comprehensive evaluation of the candidate's latest answer."""
    
    try:
        questions = state.get("questions", [])
        answers = state.get("answers", [])
        feedback = state.get("feedback", [])
        
        if not questions or not answers:
            logger.warning("No questions or answers available for evaluation")
            return state
        
        # FIX: Check if there's a new answer to evaluate
        # We should evaluate the latest answer that doesn't have feedback yet
        if len(answers) <= len(feedback):
            logger.warning("No new answer to evaluate")
            return state
        
        # FIX: Get the correct Q&A pair - the latest unanswered question
        # The questions and answers lists should be the same length at this point
        last_question_index = len(answers) - 1
        
        if last_question_index >= len(questions):
            logger.error(f"Index error: questions={len(questions)}, answers={len(answers)}")
            # Fallback: use the last question
            last_question = questions[-1] if questions else "No question available"
        else:
            last_question = questions[last_question_index]
            
        last_answer = answers[-1]
        
        logger.info(f"Evaluating answer {len(answers)} for question: {last_question[:100]}...")
        
        # Prepare evaluation prompt
        prompt_messages = EVALUATOR_PROMPT.format_messages()
        
        # Add the specific Q&A
        prompt_messages.append(HumanMessage(
            content=f"QUESTION: {last_question}\n\nANSWER: {last_answer}"
        ))
        
        # Get evaluation from LLM
        response = evaluator_llm.invoke(prompt_messages)
        evaluation_text = response.content.strip()
        
        # Parse structured evaluation
        structured_eval = parse_evaluation_response(evaluation_text)
        
        # Update state with evaluation
        state.setdefault("feedback", []).append(evaluation_text)
        
        # Update metadata with structured evaluation data
        metadata = state.setdefault("metadata", {})
        metadata["last_evaluation"] = structured_eval
        metadata["evaluation_count"] = len(state["feedback"])
        metadata["current_scores"] = structured_eval["scores"]
        
        # Calculate and store overall progress
        progress_metrics = calculate_overall_progress(state)
        metadata["progress_metrics"] = progress_metrics
        
        logger.info(f"Evaluation completed - Overall Score: {structured_eval['scores'].get('overall_score', 'N/A')}/10")
        
        return state
        
    except Exception as e:
        logger.error(f"Evaluator node failed: {e}")
        # Provide comprehensive fallback evaluation
        fallback_eval = get_fallback_evaluation()
        fallback_text = f"""Clarity: {fallback_eval['scores']['clarity']}/10
Technical Depth: {fallback_eval['scores']['technical_depth']}/10
Completeness: {fallback_eval['scores']['completeness']}/10
Relevance: {fallback_eval['scores']['relevance']}/10
Overall Score: {fallback_eval['scores']['overall_score']}/10
Strengths: {', '.join(fallback_eval['strengths'])}
Areas for Improvement: {', '.join(fallback_eval['improvements'])}
Final Feedback: {fallback_eval['final_feedback']}"""
        
        state.setdefault("feedback", []).append(fallback_text)
        state.setdefault("metadata", {})["last_evaluation"] = fallback_eval
        return state

# ---------------------------------------------------------
# Additional Utility Functions
# ---------------------------------------------------------
def generate_final_report(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a comprehensive final interview report"""
    progress_metrics = state.get("metadata", {}).get("progress_metrics", {})
    evaluations = state.get("feedback", [])
    
    if not evaluations:
        return {"error": "No evaluations available"}
    
    # Parse all evaluations
    all_scores = []
    for eval_text in evaluations:
        try:
            parsed = parse_evaluation_response(eval_text)
            all_scores.append(parsed["scores"])
        except:
            # Use fallback if parsing fails
            all_scores.append(get_fallback_evaluation()["scores"])
    
    # Calculate category averages
    categories = ["clarity", "technical_depth", "completeness", "relevance", "overall_score"]
    category_averages = {}
    
    for category in categories:
        scores = [score.get(category, 0) for score in all_scores if score.get(category)]
        category_averages[category] = round(sum(scores) / len(scores), 1) if scores else 0
    
    # Generate recommendations
    if category_averages:
        # Exclude overall_score from weakest category calculation
        score_items = [(k, v) for k, v in category_averages.items() if k != 'overall_score']
        if score_items:
            weakest_category = min(score_items, key=lambda x: x[1])[0]
        else:
            weakest_category = "clarity"
    else:
        weakest_category = "clarity"
        
    recommendations = {
        "clarity": "Practice structuring answers more clearly using STAR method",
        "technical_depth": "Focus on providing more specific technical details and examples",
        "completeness": "Ensure you address all aspects of each question thoroughly",
        "relevance": "Stay focused on directly answering what was asked"
    }
    
    return {
        "summary": {
            "role": state.get("role", "Unknown"),
            "total_questions": len(state.get("questions", [])),
            "main_questions": state.get("metadata", {}).get("main_questions_count", 0),
            "overall_score": category_averages.get("overall_score", 0),
            "performance_trend": progress_metrics.get("trend", "neutral")
        },
        "category_scores": category_averages,
        "weakest_area": weakest_category,
        "recommendation": recommendations.get(weakest_category, "Continue practicing interview questions"),
        "strengths": ["Good communication skills", "Relevant experience"] if category_averages.get("clarity", 0) > 7 else ["Willingness to learn", "Positive attitude"],
        "next_steps": [
            "Practice more technical questions in weak areas",
            "Work on answer structure and clarity",
            "Prepare specific examples from past experience"
        ]
    }