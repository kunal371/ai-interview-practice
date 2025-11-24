import streamlit as st
import time
import os
import sys

# Add parent directory to path to import utils and components
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from frontend.utils import start_interview, submit_answer, get_interview_state, end_interview
from frontend.components import (
    display_question, display_feedback, display_interview_progress,
    display_interview_history, display_final_report, answer_input_form
)

# Page configuration
st.set_page_config(
    page_title="AI Interview Practice",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .interview-container {
        max-width: 900px;
        margin: 0 auto;
    }
    .feedback-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'current_question' not in st.session_state:
        st.session_state.current_question = ""
    if 'interview_state' not in st.session_state:
        st.session_state.interview_state = None
    if 'interview_started' not in st.session_state:
        st.session_state.interview_started = False
    if 'interview_completed' not in st.session_state:
        st.session_state.interview_completed = False

def main():
    """Main Streamlit application"""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">💼 AI Interview Practice Platform</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("Interview Settings")
        
        role = st.selectbox(
            "Select Role:",
            ["Software Engineer", "Data Scientist", "Product Manager"],
            index=0
        )
        
        st.markdown("---")
        st.header("Session Info")
        
        if st.session_state.session_id:
            st.success(f"Session: {st.session_state.session_id}")
            st.info(f"Role: {st.session_state.interview_state['role'] if st.session_state.interview_state else role}")
            
            if st.button("🔄 Restart Interview"):
                for key in ['session_id', 'current_question', 'interview_state', 'interview_started', 'interview_completed']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This AI-powered interview practice platform helps you prepare for technical interviews with:
        - Real-time feedback
        - Role-specific questions
        - Progress tracking
        - Detailed evaluations
        """)
    
    # Main content area
    if not st.session_state.interview_started:
        show_welcome_screen(role)
    else:
        show_interview_interface()

# def show_welcome_screen(role: str):
#     """Display welcome screen and start interview button"""
#     st.markdown("""
#     <div class="interview-container">
#         <h2>Welcome to Your AI Interview Practice! 🚀</h2>
#         <p>Get ready for a realistic interview experience with instant feedback and personalized questions.</p>
#     </div>
#     """, unsafe_allow_html=True)
    
#     col1, col2, col3 = st.columns([1, 2, 1])
#     with col2:
#         if st.button("🎯 Start Interview", type="primary", use_container_width=True):
#             with st.spinner("Starting your interview session..."):
#                 result = start_interview(role)
                
#                 if result:
#                     st.session_state.session_id = result["session_id"]
#                     st.session_state.current_question = result["question"]
#                     st.session_state.interview_state = result["state"]
#                     st.session_state.interview_started = True
#                     st.session_state.interview_completed = False
#                     st.rerun()
#                 else:
#                     st.error("Failed to start interview. Please try again.")
    
#     # Features section
#     st.markdown("---")
#     st.markdown("### 🎯 What to Expect")
    
#     col1, col2, col3 = st.columns(3)
    
#     with col1:
#         st.markdown("#### 💡 Smart Questions")
#         st.markdown("""
#         - Role-specific technical questions
#         - Adaptive follow-up questions
#         - Progressive difficulty
#         """)
    
#     with col2:
#         st.markdown("#### 📊 Instant Feedback")
#         st.markdown("""
#         - Real-time evaluation
#         - Detailed scoring
#         - Improvement suggestions
#         """)
    
#     with col3:
#         st.markdown("#### 📈 Progress Tracking")
#         st.markdown("""
#         - Performance metrics
#         - Progress visualization
#         - Final comprehensive report
#         """)
def show_welcome_screen(role: str):
    """Display welcome screen and start interview button"""
    st.markdown("""
    <div class="interview-container">
        <h2>Welcome to Your AI Interview Practice! 🚀</h2>
        <p>Get ready for a realistic interview experience with instant feedback and personalized questions.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎯 Start Interview", type="primary", use_container_width=True):
            with st.spinner("Starting your interview session..."):
                result = start_interview(role)
                
                if result and "session_id" in result:
                    st.session_state.session_id = result["session_id"]
                    st.session_state.current_question = result["question"]
                    st.session_state.interview_state = result["state"]
                    st.session_state.interview_started = True
                    st.session_state.interview_completed = False
                    st.rerun()
                else:
                    if result and "message" in result:
                        st.error(f"Failed to start interview: {result['message']}")
                    else:
                        st.error("Failed to start interview. Please check if the API server is running.")
def show_interview_interface():
    """Display the main interview interface"""
    if st.session_state.interview_completed:
        show_completion_screen()
        return
    
    # Display progress
    if st.session_state.interview_state:
        display_interview_progress(st.session_state.interview_state)
    
    # Display current question
    if st.session_state.current_question:
        question_number = len(st.session_state.interview_state.get("questions", []))
        display_question(st.session_state.current_question, question_number)
    
    # Answer input form
    answer = answer_input_form(st.session_state.session_id, st.session_state.current_question)
    
    if answer:
        with st.spinner("Evaluating your answer..."):
            result = submit_answer(st.session_state.session_id, answer)
            
            if result:
                st.session_state.interview_state = result["state"]
                st.session_state.interview_completed = result["interview_completed"]
                
                # Show feedback for the submitted answer
                if st.session_state.interview_state["feedback"]:
                    latest_feedback = st.session_state.interview_state["feedback"][-1]
                    display_feedback(latest_feedback)
                
                # Update current question or show completion
                if not st.session_state.interview_completed and "question" in result:
                    st.session_state.current_question = result["question"]
                    st.rerun()
                elif st.session_state.interview_completed:
                    st.rerun()
    
    # Show interview history
    if st.session_state.interview_state and len(st.session_state.interview_state.get("questions", [])) > 0:
        display_interview_history(st.session_state.interview_state)

def show_completion_screen():
    """Display interview completion screen"""
    if st.session_state.interview_state:
        display_final_report(st.session_state.interview_state)
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄 Start New Interview", type="primary", use_container_width=True):
            # Reset session state
            for key in ['session_id', 'current_question', 'interview_state', 'interview_started', 'interview_completed']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    main()