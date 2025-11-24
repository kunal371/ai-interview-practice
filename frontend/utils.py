import requests
import streamlit as st
from typing import Dict, Any, Optional

# API configuration - USE 127.0.0.1 instead of localhost
API_BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 30

def start_interview(role: str = "Software Engineer") -> Optional[Dict[str, Any]]:
    """Start a new interview session"""
    try:
        st.info("🔄 Testing connection to interview server...")
        
        # Test connection first
        try:
            test_response = requests.get(f"{API_BASE_URL}/", timeout=5)
            if test_response.status_code == 200:
                st.success("✅ Connected to interview server!")
            else:
                st.error(f"❌ Server responded with error: {test_response.status_code}")
                return None
        except requests.exceptions.ConnectionError:
            st.error(f"""
            ❌ Cannot connect to the interview server at {API_BASE_URL}!
            
            Please make sure:
            1. The backend API is running: `python api.py`
            2. It's running on http://127.0.0.1:8000
            3. Check if ports are blocked by firewall
            """)
            return None
            
        st.info("🔄 Starting interview...")
        response = requests.post(
            f"{API_BASE_URL}/start-interview",
            json={"role": role},
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            st.success("✅ Interview started successfully!")
            return response.json()
        else:
            st.error(f"❌ Failed to start interview: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.error(f"❌ Connection failed to {API_BASE_URL}")
        return None
    except requests.exceptions.Timeout:
        st.error("⏰ Request timeout. Server is taking too long.")
        return None
    except Exception as e:
        st.error(f"💥 Unexpected error: {str(e)}")
        return None

def submit_answer(session_id: str, answer: str) -> Optional[Dict[str, Any]]:
    """Submit an answer to the current question"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/submit-answer",
            json={"session_id": session_id, "answer": answer},
            timeout=TIMEOUT
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"❌ Failed to submit answer: {response.text}")
            return None
    except Exception as e:
        st.error(f"❌ Error submitting answer: {str(e)}")
        return None

def get_interview_state(session_id: str) -> Optional[Dict[str, Any]]:
    """Get current interview state"""
    try:
        response = requests.get(f"{API_BASE_URL}/interview-state/{session_id}", timeout=TIMEOUT)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        st.error(f"❌ Error getting interview state: {str(e)}")
        return None

def end_interview(session_id: str) -> bool:
    """End an interview session"""
    try:
        response = requests.delete(f"{API_BASE_URL}/end-interview/{session_id}", timeout=TIMEOUT)
        return response.status_code == 200
    except Exception as e:
        st.error(f"❌ Error ending interview: {str(e)}")
        return False