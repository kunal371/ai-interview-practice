#!/usr/bin/env python3
"""
Test script for AI Interview System
Run this to test the complete interview workflow
"""

import os
import sys
import time
from dotenv import load_dotenv

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        from graph.graph import create_interview_graph, initialize_interview, run_interactive_interview
        from graph.interviewer import interviewer_node, follow_up_question_node
        from graph.evaluator import evaluator_node, generate_final_report
        from graph.state import InterviewState
        print("✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_environment():
    """Test if environment variables are set"""
    print("\n🧪 Testing environment...")
    
    groq_api_key = os.getenv('GROQ_API_KEY')
    if groq_api_key:
        print("✅ GROQ_API_KEY found")
        return True
    else:
        print("❌ GROQ_API_KEY not found. Please set it in .env file")
        return False

def test_interviewer_node():
    """Test the interviewer node"""
    print("\n🧪 Testing interviewer node...")
    
    try:
        from graph.interviewer import interviewer_node
        
        # Test state
        test_state = {
            "questions": [],
            "answers": [],
            "feedback": [],
            "role": "Software Engineer",
            "stage": "start",
            "is_follow_up": False,
            "metadata": {"main_questions_count": 0}
        }
        
        result = interviewer_node(test_state)
        
        if "questions" in result and len(result["questions"]) > 0:
            print(f"✅ Interviewer node working - Question: {result['questions'][-1][:100]}...")
            return True
        else:
            print("❌ Interviewer node failed to generate question")
            return False
            
    except Exception as e:
        print(f"❌ Interviewer node test failed: {e}")
        return False

def test_evaluator_node():
    """Test the evaluator node"""
    print("\n🧪 Testing evaluator node...")
    
    try:
        from graph.evaluator import evaluator_node
        
        # Test state with a question and answer
        test_state = {
            "questions": ["What is your experience with Python?"],
            "answers": ["I have 3 years of experience with Python, working on web development and data analysis projects."],
            "feedback": [],
            "role": "Software Engineer",
            "stage": "technical_screening",
            "metadata": {}
        }
        
        result = evaluator_node(test_state)
        
        if "feedback" in result and len(result["feedback"]) > 0:
            print(f"✅ Evaluator node working - Feedback generated")
            # Print the feedback
            feedback = result["feedback"][0]
            print(f"📊 Sample feedback:\n{feedback}")
            return True
        else:
            print("❌ Evaluator node failed to generate feedback")
            return False
            
    except Exception as e:
        print(f"❌ Evaluator node test failed: {e}")
        return False

def test_follow_up_generation():
    """Test follow-up question generation"""
    print("\n🧪 Testing follow-up question generation...")
    
    try:
        from graph.interviewer import follow_up_question_node
        
        test_state = {
            "questions": ["What is your experience with Python?"],
            "answers": ["I have basic Python experience."],
            "feedback": [],
            "role": "Software Engineer", 
            "is_follow_up": False,
            "metadata": {}
        }
        
        result = follow_up_question_node(test_state)
        
        if "questions" in result and len(result["questions"]) > 1:
            print(f"✅ Follow-up node working - Follow-up: {result['questions'][-1][:100]}...")
            return True
        else:
            print("❌ Follow-up node failed to generate question")
            return False
            
    except Exception as e:
        print(f"❌ Follow-up node test failed: {e}")
        return False

def test_final_report():
    """Test final report generation"""
    print("\n🧪 Testing final report generation...")
    
    try:
        from graph.evaluator import generate_final_report
        
        test_state = {
            "questions": [
                "What is your experience with Python?",
                "How do you handle debugging?",
                "Tell me about a challenging project."
            ],
            "answers": [
                "I have 3 years of Python experience.",
                "I use systematic debugging approaches.",
                "I worked on a complex web application."
            ],
            "feedback": [
                """Clarity: 7/10
Technical Depth: 6/10
Completeness: 7/10
Relevance: 8/10
Overall Score: 7/10
Strengths: Good communication, Relevant experience
Areas for Improvement: Add more technical details
Final Feedback: Solid performance with room for technical depth""",
                """Clarity: 8/10
Technical Depth: 7/10
Completeness: 8/10
Relevance: 9/10
Overall Score: 8/10
Strengths: Clear explanations, Good examples
Areas for Improvement: Provide more specific metrics
Final Feedback: Strong technical communication skills"""
            ],
            "role": "Software Engineer",
            "metadata": {"main_questions_count": 3}
        }
        
        report = generate_final_report(test_state)
        
        if report and "summary" in report:
            print("✅ Final report generation working!")
            print(f"📈 Overall Score: {report['summary'].get('overall_score', 'N/A')}/10")
            print(f"📊 Performance Trend: {report['summary'].get('performance_trend', 'N/A')}")
            return True
        else:
            print("❌ Final report generation failed")
            return False
            
    except Exception as e:
        print(f"❌ Final report test failed: {e}")
        return False

def test_graph_creation():
    """Test if the interview graph can be created"""
    print("\n🧪 Testing graph creation...")
    
    try:
        from graph.graph import create_interview_graph
        
        graph = create_interview_graph()
        compiled_graph = graph.compile()
        
        print("✅ Graph creation and compilation successful!")
        return True
        
    except Exception as e:
        print(f"❌ Graph creation failed: {e}")
        return False

def test_single_question_flow():
    """Test a single question-answer-evaluation flow"""
    print("\n🧪 Testing single question flow...")
    
    try:
        from graph.graph import interview_graph
        from graph.state import InterviewState
        
        # Initialize state
        initial_state: InterviewState = {
            "messages": [],
            "questions": [],
            "answers": [],
            "feedback": [],
            "role": "Software Engineer",
            "stage": "start", 
            "is_follow_up": False,
            "metadata": {
                "started_at": "2024-01-01T00:00:00Z",
                "interview_id": "test_001",
                "version": "4.0",
                "interactive_mode": False,
                "main_questions_count": 0
            }
        }
        
        # Run one iteration
        print("Running one interview iteration...")
        result_state = interview_graph.invoke(initial_state)
        
        print(f"✅ Single flow test completed!")
        print(f"   Questions asked: {len(result_state.get('questions', []))}")
        print(f"   Answers received: {len(result_state.get('answers', []))}")
        print(f"   Feedback generated: {len(result_state.get('feedback', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Single flow test failed: {e}")
        return False

def test_quick_interview():
    """Run a quick automated interview (2 questions)"""
    print("\n🧪 Testing quick automated interview...")
    
    try:
        from graph.graph import interview_graph
        from graph.state import InterviewState
        
        # Initialize state
        state: InterviewState = {
            "messages": [],
            "questions": [],
            "answers": [],
            "feedback": [],
            "role": "Software Engineer",
            "stage": "start",
            "is_follow_up": False,
            "metadata": {
                "started_at": "2024-01-01T00:00:00Z",
                "interview_id": "quick_test_001",
                "version": "4.0", 
                "interactive_mode": False,
                "main_questions_count": 0
            }
        }
        
        # Pre-defined answers for automated testing
        test_answers = [
            "I have 3 years of experience with Python and JavaScript, working on full-stack web applications. I'm proficient with React, Node.js, and various databases.",
            "When debugging, I start by reproducing the issue, then check logs, use debugging tools, and systematically isolate the problem. I recently fixed a memory leak by using Chrome DevTools.",
            "For system design, I consider scalability, reliability, and maintainability. I'd start with requirements gathering, then define APIs, data models, and choose appropriate technologies.",
            "I ensure code quality through code reviews, automated testing, and following best practices. I use tools like ESLint and Prettier for consistent code style."
        ]
        
        answer_index = 0
        
        # Run for 2 main questions
        max_iterations = 8  # Allow for follow-ups
        for i in range(max_iterations):
            print(f"\n--- Iteration {i+1} ---")
            
            # Execute graph step
            state = interview_graph.invoke(state)
            
            # Check if we need to provide an answer
            questions = state.get("questions", [])
            answers = state.get("answers", [])
            
            if len(questions) > len(answers):
                # Provide automated answer
                if answer_index < len(test_answers):
                    answer = test_answers[answer_index]
                    answer_index += 1
                else:
                    answer = "I would need to think more about this specific question."
                
                state["answers"].append(answer)
                print(f"🤖 Automated answer provided: {answer[:100]}...")
            
            # Check if interview should end
            main_questions = state.get("metadata", {}).get("main_questions_count", 0)
            if main_questions >= 2:
                print(f"🎯 Reached target of {main_questions} main questions - ending test")
                break
            
            # Safety check
            if len(state.get("questions", [])) >= 6:
                print("⚠️  Safety limit reached - ending test")
                break
        
        # Generate final report
        from graph.evaluator import generate_final_report
        final_report = generate_final_report(state)
        
        print(f"\n🎉 QUICK INTERVIEW TEST COMPLETED!")
        print(f"📊 Results:")
        print(f"   - Main questions: {state.get('metadata', {}).get('main_questions_count', 0)}")
        print(f"   - Total questions: {len(state.get('questions', []))}")
        print(f"   - Total answers: {len(state.get('answers', []))}")
        print(f"   - Total feedback: {len(state.get('feedback', []))}")
        
        if final_report and "summary" in final_report:
            print(f"   - Overall score: {final_report['summary'].get('overall_score', 'N/A')}/10")
        
        return True
        
    except Exception as e:
        print(f"❌ Quick interview test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_comprehensive_test():
    """Run all tests"""
    print("🚀 Starting Comprehensive Interview System Tests")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_environment,
        test_interviewer_node,
        test_evaluator_node, 
        test_follow_up_generation,
        test_final_report,
        test_graph_creation,
        test_single_question_flow,
        test_quick_interview
    ]
    
    results = []
    for test in tests:
        try:
            success = test()
            results.append((test.__name__, success))
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            results.append((test.__name__, False))
        
        time.sleep(1)  # Brief pause between tests
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 ALL TESTS PASSED! The interview system is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    return passed == len(tests)

def test_interactive_mode():
    """Test the full interactive mode (manual test)"""
    print("\n🎯 Testing Interactive Mode")
    print("=" * 60)
    print("This will run a REAL interactive interview.")
    print("You'll need to provide answers manually.")
    print("=" * 60)
    
    response = input("Do you want to run an interactive test? (y/n): ").strip().lower()
    
    if response == 'y':
        try:
            from graph.graph import run_interactive_interview
            
            print("\nChoose a role:")
            print("1. Software Engineer")
            print("2. Data Scientist") 
            print("3. Product Manager")
            
            choice = input("Enter choice (1-3, default 1): ").strip()
            
            roles = {
                "1": "Software Engineer",
                "2": "Data Scientist", 
                "3": "Product Manager"
            }
            
            role = roles.get(choice, "Software Engineer")
            
            print(f"\nStarting interactive interview for {role}...")
            result = run_interactive_interview(role)
            
            if result["success"]:
                print("🎉 Interactive test completed successfully!")
                return True
            else:
                print(f"❌ Interactive test failed: {result.get('error', 'Unknown error')}")
                return False
                
        except Exception as e:
            print(f"❌ Interactive test crashed: {e}")
            return False
    else:
        print("Skipping interactive test.")
        return True

if __name__ == "__main__":
    # Run comprehensive tests
    all_passed = run_comprehensive_test()
    
    # Optionally run interactive test
    if all_passed:
        print("\n" + "=" * 60)
        interactive_choice = input("Run interactive test? (y/n): ").strip().lower()
        if interactive_choice == 'y':
            test_interactive_mode()
    
    print("\n🎊 Testing completed!")