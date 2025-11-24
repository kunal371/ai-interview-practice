# # graph/graph.py
# from typing import Dict, Any, Literal
# from langgraph.graph import StateGraph, END
# import logging
# from graph.state import InterviewState
# from graph.interviewer import interviewer_node, generate_follow_up_question
# from graph.evaluator import evaluator_node, generate_final_report

# # Logging setup
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Simple counter to track main questions
# main_question_count = 0

# # ---------------------------------------------------------
# # Custom Node: REAL User Input (Interactive)
# # ---------------------------------------------------------
# def user_input_node(state: InterviewState) -> InterviewState:
#     """
#     Gets REAL user input for the answer.
#     """
#     try:
#         # Get the last question asked
#         if not state["questions"]:
#             logger.error("No questions available for user to answer")
#             return state
            
#         last_question = state["questions"][-1]
        
#         print("\n" + "=" * 60)
#         print("💼 INTERVIEWER QUESTION:")
#         print(f"   {last_question}")
#         print("=" * 60)
        
#         # Get REAL user input
#         user_answer = input("👤 YOUR ANSWER: ").strip()
        
#         # Validate input
#         if not user_answer:
#             user_answer = "I would need to think more about this question and gather relevant information."
#             print("   ⚠️  Using default answer (you didn't type anything)")
        
#         # Add the REAL user answer to state
#         state["answers"].append(user_answer)
#         logger.info(f"User provided answer: {user_answer[:100]}...")
        
#         print("   ✅ Answer recorded! Moving to evaluation...")
        
#         return state
        
#     except Exception as e:
#         logger.error(f"Error in user input node: {e}")
#         state["answers"].append("I encountered a technical issue while answering.")
#         return state

# # ---------------------------------------------------------
# # SIMPLE Follow-up Decision
# # ---------------------------------------------------------
# def should_ask_followup(state: InterviewState) -> Literal["ask_followup", "next_question"]:
#     """
#     Simple decision: ask follow-up only if answer was short and we have few questions.
#     """
#     global main_question_count
    
#     try:
#         # Don't ask follow-ups if we already have enough main questions
#         if main_question_count >= 5:
#             return "next_question"
            
#         if not state.get("answers"):
#             return "next_question"
            
#         last_answer = state["answers"][-1]
#         total_questions = len(state.get("questions", []))
        
#         # Ask follow-up only if:
#         # 1. Answer was very short (< 20 words) AND
#         # 2. We have less than 8 total questions AND  
#         # 3. We're not in the last main question
#         if (len(last_answer.split()) < 20 and 
#             total_questions < 8 and 
#             main_question_count < 4):
            
#             print("🔄 Asking follow-up (short answer)")
#             return "ask_followup"
        
#         # Otherwise, move to next main question
#         return "next_question"
        
#     except Exception as e:
#         logger.error(f"Error in follow-up decision: {e}")
#         return "next_question"

# def follow_up_question_node(state: InterviewState) -> InterviewState:
#     """
#     Generate and ask a follow-up question based on last answer.
#     """
#     try:
#         if not state.get("answers"):
#             return state
            
#         last_answer = state["answers"][-1]
        
#         print("\n🔍 FOLLOW-UP QUESTION:")
        
#         # Generate context-aware follow-up question
#         follow_up_question = generate_follow_up_question(state, last_answer)
        
#         if not follow_up_question or len(follow_up_question) < 10:
#             # Fallback follow-up questions
#             follow_up_questions = [
#                 "Could you elaborate more on that?",
#                 "Can you give me a specific example?",
#                 "What was the most challenging part of that?",
#                 "How would you approach this differently today?",
#             ]
#             import random
#             follow_up_question = random.choice(follow_up_questions)
        
#         state["questions"].append(follow_up_question)
#         print(f"   {follow_up_question}")
        
#         return state
        
#     except Exception as e:
#         logger.error(f"Error in follow-up question node: {e}")
#         return state

# # ---------------------------------------------------------
# # SIMPLE Continue Decision
# # ---------------------------------------------------------
# def should_continue(state: InterviewState) -> Literal["end_interview", "continue_interview"]:
#     """
#     Simple decision: continue until we have 4-6 main questions.
#     """
#     global main_question_count
    
#     try:
#         questions = state.get("questions", [])
        
#         # Count main questions (non-follow-up)
#         main_questions = [q for q in questions if not any(
#             keyword in q.lower() for keyword in 
#             ["follow", "elaborate", "specific example", "could you", "can you", "what was", "how would"]
#         )]
        
#         main_question_count = len(main_questions)
#         total_questions = len(questions)
        
#         print(f"🔍 Progress: {main_question_count} main questions, {total_questions} total questions")
        
#         # Continue until we have at least 4 main questions
#         if main_question_count < 4:
#             print("✅ Continuing (need more main questions)")
#             return "continue_interview"
        
#         # End if we have 6+ main questions or 10+ total questions
#         if main_question_count >= 6 or total_questions >= 10:
#             print(f"🎯 Ending: {main_question_count} main questions completed")
#             return "end_interview"
        
#         # Small chance to continue for one more question
#         import random
#         if random.random() < 0.3:  # 30% chance for one more question
#             print("✅ Continuing (one more question)")
#             return "continue_interview"
#         else:
#             print("🎯 Ending (natural conclusion)")
#             return "end_interview"
        
#     except Exception as e:
#         logger.error(f"Error in should_continue: {e}")
#         return "continue_interview"

# # ---------------------------------------------------------
# # Final Node: Generate Interview Report
# # ---------------------------------------------------------
# def final_report_node(state: InterviewState) -> InterviewState:
#     """
#     Generate final report and conclude interview.
#     """
#     try:
#         print("\n" + "=" * 60)
#         print("📊 GENERATING FINAL INTERVIEW REPORT")
#         print("=" * 60)
        
#         # Generate comprehensive final report
#         final_report = generate_final_report(state)
        
#         # Store report in metadata
#         state.setdefault("metadata", {})["final_report"] = final_report
#         state.setdefault("metadata", {})["interview_completed"] = True
#         state.setdefault("metadata", {})["total_questions"] = len(state.get("questions", []))
        
#         # Display final report to user
#         if final_report:
#             summary = final_report.get('summary', {})
#             category_scores = final_report.get('category_scores', {})
            
#             print("🎉 INTERVIEW COMPLETED!")
#             print(f"\n📈 YOUR FINAL SCORE: {summary.get('overall_score', 'N/A')}/10")
#             print(f"📊 Performance Trend: {summary.get('performance_trend', 'N/A').upper()}")
#             print(f"👔 Role: {summary.get('role', 'N/A')}")
#             print(f"📝 Total Questions: {len(state.get('questions', []))}")
            
#             print(f"\n📋 CATEGORY SCORES:")
#             for category, score in category_scores.items():
#                 if category != 'overall_score':
#                     print(f"   {category.replace('_', ' ').title()}: {score}/10")
            
#             print(f"\n💪 STRENGTHS:")
#             for strength in final_report.get('strengths', []):
#                 print(f"   ✅ {strength}")
            
#             print(f"\n📝 RECOMMENDATION:")
#             print(f"   🎯 {final_report.get('recommendation', 'N/A')}")
        
#         print("\n" + "=" * 60)
#         print("🎊 THANK YOU FOR COMPLETING THE INTERVIEW!")
#         print("=" * 60)
        
#         return state
        
#     except Exception as e:
#         logger.error(f"Error in final report node: {e}")
#         return state

# # ---------------------------------------------------------
# # Build SIMPLE Interview Graph
# # ---------------------------------------------------------
# def create_interview_graph() -> StateGraph:
#     """
#     Create simple interview graph that guarantees multiple main questions.
#     """
#     # Initialize graph with state schema
#     workflow = StateGraph(InterviewState)
    
#     # Add nodes
#     workflow.add_node("interviewer", interviewer_node)
#     workflow.add_node("user_input", user_input_node)
#     workflow.add_node("evaluator", evaluator_node)
#     workflow.add_node("followup_question", follow_up_question_node)
#     workflow.add_node("final_report", final_report_node)
    
#     # Set entry point
#     workflow.set_entry_point("interviewer")
    
#     # Simple flow: interviewer → user_input → evaluator → decide next
#     workflow.add_edge("interviewer", "user_input")
#     workflow.add_edge("user_input", "evaluator")
    
#     # After evaluation, decide: follow-up or check if we should continue?
#     workflow.add_conditional_edges(
#         "evaluator",
#         should_ask_followup,
#         {
#             "ask_followup": "followup_question",
#             "next_question": "interviewer"  # Go to interviewer for next MAIN question
#         }
#     )
    
#     # After follow-up question, go to user input
#     workflow.add_edge("followup_question", "user_input")
    
#     # After interviewer asks a NEW question, check if we should end
#     workflow.add_conditional_edges(
#         "interviewer",
#         should_continue,
#         {
#             "continue_interview": "user_input",
#             "end_interview": "final_report"
#         }
#     )
    
#     # Final edge
#     workflow.add_edge("final_report", END)
    
#     return workflow

# # ---------------------------------------------------------
# # Graph Compilation
# # ---------------------------------------------------------
# interview_graph = create_interview_graph().compile()

# # ---------------------------------------------------------
# # Utility Functions
# # ---------------------------------------------------------
# def initialize_interview(role: str = "Software Engineer") -> InterviewState:
#     """
#     Initialize a new interview session.
#     """
#     global main_question_count
#     main_question_count = 0  # Reset counter
    
#     return {
#         "messages": [],
#         "questions": [],
#         "answers": [],
#         "feedback": [],
#         "role": role,
#         "stage": "start",
#         "metadata": {
#             "started_at": "2024-01-01T00:00:00Z", 
#             "interview_id": f"int_{hash(role) % 10000}",
#             "version": "3.0",
#             "interactive_mode": True
#         }
#     }

# def run_interactive_interview(role: str = "Software Engineer") -> Dict[str, Any]:
#     """
#     Run a complete INTERACTIVE interview session.
#     """
#     global main_question_count
    
#     try:
#         # Initialize state
#         initial_state = initialize_interview(role)
        
#         print("🎯 WELCOME TO AI-POWERED INTERVIEW PRACTICE")
#         print("=" * 60)
#         print(f"👔 Role: {role}")
#         print(f"📝 You will be asked 4-6 main questions with some follow-ups.")
#         print(f"📊 After each answer, you'll get immediate feedback.")
#         print("=" * 60)
#         input("Press Enter to start the interview...")
        
#         logger.info(f"Starting INTERACTIVE interview for role: {role}")
        
#         # Execute graph with safety limit
#         current_state = initial_state
#         max_iterations = 15
        
#         for iteration in range(max_iterations):
#             print(f"\n📋 Iteration: {iteration + 1}")
            
#             # Execute next step in graph
#             current_state = interview_graph.invoke(current_state)
            
#             # Show feedback if available
#             if (current_state.get("feedback") and 
#                 len(current_state["feedback"]) > iteration):
                
#                 latest_feedback = current_state["feedback"][-1]
#                 print("\n" + "=" * 50)
#                 print("📊 IMMEDIATE FEEDBACK:")
#                 print("=" * 50)
#                 print(latest_feedback)
#                 print("=" * 50)
            
#             # Check if interview is complete
#             if current_state.get("metadata", {}).get("interview_completed", False):
#                 logger.info("Interview completed via graph execution")
#                 break
        
#         # Ensure final report
#         if not current_state.get("metadata", {}).get("final_report"):
#             current_state.setdefault("metadata", {})["final_report"] = generate_final_report(current_state)
        
#         # Final stats
#         main_questions = len([q for q in current_state.get("questions", []) if not any(
#             keyword in q.lower() for keyword in 
#             ["follow", "elaborate", "specific example", "could you", "can you"]
#         )])
        
#         print(f"\n🎉 INTERVIEW COMPLETED: {main_questions} main questions asked")
        
#         return {
#             "success": True,
#             "final_state": current_state,
#             "total_questions": len(current_state.get("questions", [])),
#             "main_questions": main_questions,
#             "final_report": current_state.get("metadata", {}).get("final_report", {})
#         }
        
#     except Exception as e:
#         logger.error(f"Error running interactive interview: {e}")
#         return {
#             "success": False,
#             "error": str(e)
#         }


from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
import logging
from graph.state import InterviewState
from graph.interviewer import interviewer_node, follow_up_question_node
from graph.evaluator import evaluator_node, generate_final_report

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------
# Custom Node: REAL User Input (Interactive)
# ---------------------------------------------------------
def user_input_node(state: InterviewState) -> InterviewState:
    """
    Gets REAL user input for the answer.
    """
    try:
        # Get the last question asked
        if not state["questions"]:
            logger.error("No questions available for user to answer")
            return state
            
        last_question = state["questions"][-1]
        
        print("\n" + "=" * 60)
        print("💼 INTERVIEWER QUESTION:")
        print(f"   {last_question}")
        print("=" * 60)
        
        # Get REAL user input
        user_answer = input("👤 YOUR ANSWER: ").strip()
        
        # Validate input
        if not user_answer:
            user_answer = "I would need to think more about this question and gather relevant information."
            print("   ⚠️  Using default answer (you didn't type anything)")
        
        # Add the REAL user answer to state
        state["answers"].append(user_answer)
        logger.info(f"User provided answer: {user_answer[:100]}...")
        
        print("   ✅ Answer recorded! Moving to evaluation...")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in user input node: {e}")
        # Ensure we always have an answer even if input fails
        state.setdefault("answers", []).append("I encountered a technical issue while answering.")
        return state
# ---------------------------------------------------------
# Follow-up Decision Logic
# ---------------------------------------------------------
def should_ask_followup(state: InterviewState) -> Literal["ask_followup", "next_main_question", "end_interview"]:
    """
    Decide whether to ask follow-up, next main question, or end interview.
    """
    try:
        questions = state.get("questions", [])
        answers = state.get("answers", [])
        main_questions_count = state.get("metadata", {}).get("main_questions_count", 0)
        
        # Count follow-ups for the current main question
        current_main_followups = 0
        for i in range(len(questions)-1, -1, -1):
            # FIX: Check if this was a follow-up question
            # We need to track this differently - let's check question content
            question = questions[i].lower()
            is_follow_up = any(keyword in question for keyword in 
                              ['elaborate', 'specific example', 'could you', 'can you', 'what was', 'how would', 'follow'])
            if is_follow_up:
                current_main_followups += 1
            else:
                break
        
        logger.info(f"Main questions: {main_questions_count}, Current follow-ups: {current_main_followups}")
        
        # End interview if we have enough main questions
        if main_questions_count >= 6:
            return "end_interview"
        
        # Safety: Don't allow more than 3 follow-ups per main question
        if current_main_followups >= 3:
            return "next_main_question"
        
        # Ask follow-up if:
        # 1. We have less than 2 follow-ups for current main question AND
        # 2. We have an answer to evaluate AND  
        # 3. The answer was relatively short (< 30 words) OR we want to probe deeper
        if (current_main_followups < 2 and 
            len(answers) > 0 and 
            len(answers) == len(questions)):
            
            last_answer = answers[-1]
            answer_word_count = len(last_answer.split())
            
            # Higher chance for follow-up if answer was short
            import random
            follow_up_chance = 0.7 if answer_word_count < 30 else 0.4
            
            if random.random() < follow_up_chance:
                print("🔄 Decided to ask follow-up question")
                return "ask_followup"
        
        # Otherwise, move to next main question
        return "next_main_question"
        
    except Exception as e:
        logger.error(f"Error in follow-up decision: {e}")
        return "next_main_question"

# ---------------------------------------------------------
# Continue Decision Logic
# ---------------------------------------------------------
def should_continue_interview(state: InterviewState) -> Literal["continue_interview", "end_interview"]:
    """
    Decide whether to continue or end the interview.
    """
    try:
        main_questions_count = state.get("metadata", {}).get("main_questions_count", 0)
        total_questions = len(state.get("questions", []))
        
        logger.info(f"Checking continuation: {main_questions_count} main questions, {total_questions} total")
        
        # End conditions:
        # 1. We have 6+ main questions OR
        # 2. We have 10+ total questions OR
        # 3. We have at least 4 main questions and random chance says end
        if (main_questions_count >= 6 or 
            total_questions >= 10 or
            (main_questions_count >= 4 and main_questions_count < 6)):
            
            # For 4-5 main questions, give 50% chance to continue
            if main_questions_count >= 4 and main_questions_count < 6:
                import random
                if random.random() < 0.5:
                    print("✅ Continuing with one more main question")
                    return "continue_interview"
            
            print(f"🎯 Ending interview: {main_questions_count} main questions completed")
            return "end_interview"
        
        # Continue otherwise
        print("✅ Continuing interview")
        return "continue_interview"
        
    except Exception as e:
        logger.error(f"Error in continuation decision: {e}")
        return "continue_interview"

# ---------------------------------------------------------
# Final Node: Generate Interview Report
# ---------------------------------------------------------
def final_report_node(state: InterviewState) -> InterviewState:
    """
    Generate final report and conclude interview.
    """
    try:
        print("\n" + "=" * 60)
        print("📊 GENERATING FINAL INTERVIEW REPORT")
        print("=" * 60)
        
        # Generate comprehensive final report
        final_report = generate_final_report(state)
        
        # Store report in metadata
        state.setdefault("metadata", {})["final_report"] = final_report
        state.setdefault("metadata", {})["interview_completed"] = True
        state.setdefault("metadata", {})["total_questions"] = len(state.get("questions", []))
        
        # Display final report to user
        if final_report and "error" not in final_report:
            summary = final_report.get('summary', {})
            category_scores = final_report.get('category_scores', {})
            
            print("🎉 INTERVIEW COMPLETED!")
            print(f"\n📈 YOUR FINAL SCORE: {summary.get('overall_score', 'N/A')}/10")
            print(f"📊 Performance Trend: {summary.get('performance_trend', 'N/A').upper()}")
            print(f"👔 Role: {summary.get('role', 'N/A')}")
            print(f"📝 Main Questions: {summary.get('main_questions', 'N/A')}")
            print(f"📋 Total Questions: {summary.get('total_questions', 'N/A')}")
            
            print(f"\n📋 CATEGORY SCORES:")
            for category, score in category_scores.items():
                if category != 'overall_score':
                    print(f"   {category.replace('_', ' ').title()}: {score}/10")
            
            print(f"\n💪 STRENGTHS:")
            for strength in final_report.get('strengths', []):
                print(f"   ✅ {strength}")
            
            print(f"\n🎯 RECOMMENDATION:")
            print(f"   {final_report.get('recommendation', 'N/A')}")
            
            print(f"\n📝 NEXT STEPS:")
            for step in final_report.get('next_steps', []):
                print(f"   • {step}")
        else:
            print("❌ Could not generate final report due to missing data")
        
        print("\n" + "=" * 60)
        print("🎊 THANK YOU FOR COMPLETING THE INTERVIEW!")
        print("=" * 60)
        
        return state
        
    except Exception as e:
        logger.error(f"Error in final report node: {e}")
        return state

# ---------------------------------------------------------
# Build Interview Graph
# ---------------------------------------------------------
def create_interview_graph() -> StateGraph:
    """
    Create interview graph with proper flow control.
    """
    # Initialize graph with state schema
    workflow = StateGraph(InterviewState)
    
    # Add nodes
    workflow.add_node("interviewer", interviewer_node)  # Main questions
    workflow.add_node("user_input", user_input_node)    # Get user answers
    workflow.add_node("evaluator", evaluator_node)      # Evaluate answers
    workflow.add_node("followup_question", follow_up_question_node)  # Follow-up questions
    workflow.add_node("final_report", final_report_node)  # Final report
    
    # Set entry point - start with first main question
    workflow.set_entry_point("interviewer")
    
    # After main question → get user input
    workflow.add_edge("interviewer", "user_input")
    
    # After user input → evaluate the answer
    workflow.add_edge("user_input", "evaluator")
    
    # After evaluation → decide: follow-up, next main question, or end
    workflow.add_conditional_edges(
        "evaluator",
        should_ask_followup,
        {
            "ask_followup": "followup_question",
            "next_main_question": "interviewer", 
            "end_interview": "final_report"
        }
    )
    
    # After follow-up question → get user input again
    workflow.add_edge("followup_question", "user_input")
    
    # After interviewer (main question) → check if we should continue
    workflow.add_conditional_edges(
        "interviewer", 
        should_continue_interview,
        {
            "continue_interview": "user_input",
            "end_interview": "final_report"
        }
    )
    
    # Final edge
    workflow.add_edge("final_report", END)
    
    return workflow

# ---------------------------------------------------------
# Graph Compilation
# ---------------------------------------------------------
interview_graph = create_interview_graph().compile()

# ---------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------
def initialize_interview(role: str = "Software Engineer") -> InterviewState:
    """
    Initialize a new interview session.
    """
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
            "version": "4.0",
            "interactive_mode": True,
            "main_questions_count": 0
        }
    }

def run_interactive_interview(role: str = "Software Engineer") -> Dict[str, Any]:
    """
    Run a complete INTERACTIVE interview session.
    """
    try:
        # Initialize state
        initial_state = initialize_interview(role)
        
        print("🎯 WELCOME TO AI-POWERED INTERVIEW PRACTICE")
        print("=" * 60)
        print(f"👔 Role: {role}")
        print(f"📝 You will be asked 4-6 main questions with 1-2 follow-ups each.")
        print(f"📊 After each answer, you'll get immediate feedback.")
        print("=" * 60)
        input("Press Enter to start the interview...")
        
        logger.info(f"Starting INTERACTIVE interview for role: {role}")
        
        # Execute graph with safety limit
        current_state = initial_state
        max_iterations = 20  # Increased for follow-ups
        
        for iteration in range(max_iterations):
            print(f"\n📋 Iteration: {iteration + 1}")
            
            # Execute next step in graph
            current_state = interview_graph.invoke(current_state)
            
            # Show feedback if available
            if (current_state.get("feedback") and 
                len(current_state["feedback"]) > iteration):
                
                latest_feedback = current_state["feedback"][-1]
                print("\n" + "=" * 50)
                print("📊 IMMEDIATE FEEDBACK:")
                print("=" * 50)
                print(latest_feedback)
                print("=" * 50)
            
            # Check if interview is complete
            if current_state.get("metadata", {}).get("interview_completed", False):
                logger.info("Interview completed via graph execution")
                break
            
            # Safety check - don't exceed reasonable limits
            if len(current_state.get("questions", [])) >= 15:
                print("⚠️  Safety limit reached - ending interview")
                break
        
        # Ensure final report
        if not current_state.get("metadata", {}).get("final_report"):
            current_state.setdefault("metadata", {})["final_report"] = generate_final_report(current_state)
        
        # Final stats
        main_questions = current_state.get("metadata", {}).get("main_questions_count", 0)
        total_questions = len(current_state.get("questions", []))
        
        print(f"\n🎉 INTERVIEW COMPLETED: {main_questions} main questions, {total_questions} total questions")
        
        return {
            "success": True,
            "final_state": current_state,
            "total_questions": total_questions,
            "main_questions": main_questions,
            "final_report": current_state.get("metadata", {}).get("final_report", {})
        }
        
    except Exception as e:
        logger.error(f"Error running interactive interview: {e}")
        return {
            "success": False,
            "error": str(e)
        }
        
def initialize_interview(role: str = "Software Engineer") -> InterviewState:
    """
    Initialize a new interview session.
    """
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