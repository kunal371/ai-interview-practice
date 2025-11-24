Overview
The AI Interview Practice Platform is a comprehensive system that helps job seekers prepare for technical interviews using AI-powered questioning, real-time feedback, and personalized evaluations. The system simulates realistic interview scenarios across multiple roles including Software Engineer, Data Scientist, and Product Manager.

Backend Architecture 
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   FastAPI       │    │   LangGraph      │    │   Groq LLM      │
│   Server        │◄──►│   Workflow       │◄──►│   Integration   │
│  (Port: 8000)   │    │   Engine         │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Session       │    │   Interview      │    │   Evaluation    │
│   Management    │    │   State Machine  │    │   Engine        │
└─────────────────┘    └──────────────────┘    └─────────────────┘


uick Start
Prerequisites
Python 3.8+

Groq API Key

Git

Installation & Setup
Clone the Repository

bash
git clone <repository-url>
cd eight_fold
Create Virtual Environment

bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# Mac/Linux
source myenv/bin/activate
Install Dependencies

bash
pip install -r requirements.txt
Environment Configuration
Create a .env file in the root directory:

env
GROQ_API_KEY=your_groq_api_key_here
Get Groq API Key

Visit Groq Console

Create an account and generate API key

Add the key to your .env file

Running the Application
Start the Backend API (Terminal 1)

bash
python api.py
Expected output:

text
🚀 Starting AI Interview API...
INFO: Uvicorn running on http://0.0.0.0:8000
Start the Frontend (Terminal 2)

bash
cd frontend
streamlit run app.py
Expected output:

text
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
Access the Application

Open your browser and go to http://localhost:8501

Select your desired role and start practicing!

📁 Project Structure
text
eight_fold/
├── graph/                          # Core interview logic
│   ├── __init__.py
│   ├── state.py                    # Interview state definitions
│   ├── interviewer.py              # Question generation logic
│   ├── evaluator.py               # Answer evaluation logic
│   └── graph.py                   # LangGraph workflow definition
├── frontend/                       # Streamlit user interface
│   ├── app.py                     # Main application
│   ├── components.py              # UI components
│   └── utils.py                   # API utilities
├── myenv/                         # Virtual environment
├── api.py                         # FastAPI backend server
├── requirements.txt               # Python dependencies
├── .env                          # Environment variables
└── README.md                     # This file
🎯 Core Components
1. Interview Workflow Engine (graph/graph.py)
Purpose: Manages the interview state machine

Features:

Sequential question-answer-evaluation flow

Adaptive follow-up question generation

Progress tracking and interview completion logic

Key Functions:

interviewer_node(): Generates context-aware questions

evaluator_node(): Provides real-time feedback

should_ask_followup(): Determines when to probe deeper

2. Question Generation (graph/interviewer.py)
Models: Groq's Gemma2-9b-it & Llama-3.1-8b-instant

Features:

Role-specific question banks

Progressive difficulty scaling

Context-aware follow-up questions

Question Types:

Technical screening

Deep dive problems

Behavioral questions

System design scenarios

3. Evaluation Engine (graph/evaluator.py)
Evaluation Criteria:

Clarity (30% weight)

Technical Depth (40% weight)

Completeness (20% weight)

Relevance (10% weight)

Output: Structured feedback with scores and improvement suggestions

4. Backend API (api.py)
Framework: FastAPI with CORS support

Endpoints:

POST /start-interview: Initialize new session

POST /submit-answer: Process user responses

GET /interview-state/{id}: Retrieve session state

DELETE /end-interview/{id}: Clean up sessions

5. Frontend Interface (frontend/)
Framework: Streamlit

Features:

Real-time interview interface

Progress visualization

Interactive feedback display

Session management