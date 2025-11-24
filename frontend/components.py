import streamlit as st
from typing import Dict, Any, List

def display_question(question: str, question_number: int):
    """Display the current question"""
    st.markdown(f"### 💼 Question {question_number}")
    st.markdown(f"**{question}**")
    st.markdown("---")

def display_feedback(feedback_text: str):
    """Display feedback for the last answer"""
    if feedback_text:
        st.markdown("### 📊 Feedback")
        
        # Parse and display feedback in a structured way
        lines = feedback_text.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('Clarity:') or line.startswith('Technical Depth:') or line.startswith('Completeness:') or line.startswith('Relevance:') or line.startswith('Overall Score:'):
                parts = line.split(':')
                if len(parts) == 2:
                    metric, score = parts[0].strip(), parts[1].strip()
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.write(f"**{metric}**")
                    with col2:
                        st.write(score)
            elif line.startswith('Strengths:'):
                st.markdown("**✅ Strengths:**")
            elif line.startswith('Areas for Improvement:'):
                st.markdown("**📝 Areas for Improvement:**")
            elif line.startswith('Final Feedback:'):
                feedback = line.replace('Final Feedback:', '').strip()
                st.markdown(f"**🎯 Final Feedback:** {feedback}")
            elif line.startswith('-') and line != '-':
                st.write(f"• {line[1:].strip()}")
        
        st.markdown("---")

def display_interview_progress(state: Dict[str, Any]):
    """Display interview progress"""
    metadata = state.get("metadata", {})
    main_questions = metadata.get("main_questions_count", 0)
    total_questions = metadata.get("total_questions", 0)
    progress_metrics = metadata.get("progress_metrics", {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Main Questions", main_questions)
    
    with col2:
        st.metric("Total Questions", total_questions)
    
    with col3:
        overall_score = progress_metrics.get("overall_score", 0)
        st.metric("Overall Score", f"{overall_score}/10" if overall_score > 0 else "N/A")
    
    # Progress bar
    if main_questions > 0:
        progress = min(main_questions / 6, 1.0)  # Assuming 6 main questions max
        st.progress(progress)
        st.caption(f"Progress: {main_questions}/6 main questions")

def display_interview_history(state: Dict[str, Any]):
    """Display interview history (questions and answers)"""
    questions = state.get("questions", [])
    answers = state.get("answers", [])
    feedback = state.get("feedback", [])
    
    if questions:
        st.markdown("### 📝 Interview History")
        
        for i, (question, answer) in enumerate(zip(questions, answers), 1):
            with st.expander(f"Q{i}: {question[:80]}..." if len(question) > 80 else f"Q{i}: {question}"):
                st.markdown(f"**Your Answer:** {answer}")
                
                # Show feedback if available
                if i <= len(feedback) and feedback[i-1]:
                    st.markdown("**Feedback:**")
                    st.info(feedback[i-1])

def display_final_report(state: Dict[str, Any]):
    """Display final interview report"""
    metadata = state.get("metadata", {})
    final_report = metadata.get("final_report", {})
    
    if final_report and isinstance(final_report, dict):
        st.markdown("## 🎉 Interview Completed!")
        st.balloons()
        
        summary = final_report.get("summary", {})
        category_scores = final_report.get("category_scores", {})
        
        # Overall score
        overall_score = summary.get("overall_score", 0)
        st.markdown(f"### 📈 Final Score: **{overall_score}/10**")
        
        # Category scores
        if category_scores:
            st.markdown("### 📊 Category Scores")
            for category, score in category_scores.items():
                if category != 'overall_score':
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.write(f"**{category.replace('_', ' ').title()}**")
                    with col2:
                        st.write(f"{score}/10")
        
        # Recommendations
        recommendation = final_report.get("recommendation")
        if recommendation:
            st.markdown("### 🎯 Recommendation")
            st.info(recommendation)
        
        # Next steps
        next_steps = final_report.get("next_steps", [])
        if next_steps:
            st.markdown("### 📝 Next Steps")
            for step in next_steps:
                st.write(f"• {step}")
    else:
        st.markdown("## 🎉 Interview Completed!")
        st.success("Congratulations on completing the interview!")

def answer_input_form(session_id: str, current_question: str):
    """Display answer input form"""
    st.markdown("### 👤 Your Answer")
    
    with st.form(key="answer_form"):
        answer = st.text_area(
            "Type your answer here:",
            height=150,
            placeholder="Provide a detailed answer to the question above...",
            key=f"answer_{session_id}"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submit_button = st.form_submit_button("📤 Submit Answer")
        with col2:
            if st.form_submit_button("🔄 Skip Question"):
                answer = "I prefer to skip this question and move to the next one."
                submit_button = True
        
        if submit_button and answer:
            return answer
    return None