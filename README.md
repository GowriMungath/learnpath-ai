# LearnPath-AI

An intelligent multi-agent system that creates personalized learning paths using Google's Gemini AI.

## DEMO:
https://github.com/user-attachments/assets/295c9d92-57e5-4d6e-9733-92a908577a99



## Problem Statement

Learning new skills is challenging because:

- **Information Overload**: Thousands of resources available, but which ones are quality?
- **No Clear Path**: Learners don't know where to start or what to learn next.
- **One-Size-Fits-All**: Generic courses don't match individual learning styles and time constraints.
- **Lack of Structure**: Random tutorials don't build on each other systematically.
- **No Progress Tracking**: Hard to stay motivated without tracking progress.

**Result:** Most people start learning but give up within weeks due to confusion and lack of direction.


## Solution Overview

LearnPath-AI is a multi-agent system that creates personalized, structured learning paths tailored to individual needs. It:

- Analyzes your learning goals and preferences. (Goal Analyzer Agent)
- Designs a custom curriculum with modules and topics. (Curriculum Designer Agent)
- Finds high-quality resources matched to your learning style. (Resource Finder Agent)
- Builds a realistic study schedule based on your availability. (Schedule Builder Agent)
- Tracks your progress and keeps you motivated. (Progress Tracker Agent)

A **multi-agent architecture** allows each agent to specialize in a task while working together seamlessly.


## 🏗 Architecture - High-Level Overview

![LearnPath AI System](docs/architecture.png)

### Agent Flow

![LearnPath AI Agent Flow](docs/agent_flow.png)

## ✨ Key Features

### Multi-Agent System
- **5 Specialized Agents**: Each focused on one task.
- **Sequential & Parallel Processing**: Efficient workflow.
- **Agent Coordination**: Seamless data passing.

### Memory & Personalization
- **User Profiles**: Stores learning preferences.
- **Learning History**: Tracks completed skills.
- **Preference Learning**: Improves recommendations over time.

### Custom Tools
- **Difficulty Estimator**: Assesses skill complexity.
- **Time Calculator**: Estimates learning duration.
- **Resource Scorer**: Evaluates resource quality (1–10 scale).

### Progress Tracking
- **Module Completion**: Track finished modules.
- **Study Sessions**: Log study time.
- **Statistics**: Hours logged, streaks, completion rates.

### User Interface
- **Interactive CLI**: Easy-to-use menu system.
- **Input Validation**: Helpful error messages.
- **Progress Visualization**: Clear status displays.

### Observability
- **Logging**: All agent decisions and actions.
- **Tracing**: Full execution flow tracking.
- **Metrics Dashboard**: Performance monitoring.

## 🚀 Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/learnpath-ai.git
cd learnpath-ai
```

### 2. Create a Virtual Environment

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```


### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## 4. Get Gemini API Key
1. Go to [Google AI Studio](https://studio.google.com/).
2. Click **Get API Key**.
3. Create a new API key and copy it.


## 5. Configure Environment
Create a `.env` file in the project root:
```bash
GEMINI_API_KEY=your_api_key_here
```
⚠️ **Important:** Never commit `.env` to Git!

## 💻 Usage

Run the CLI to start the application:
```bash
python cli.py
```
## Features
- Create learning paths
- View all paths
- Track progress
- Log study sessions
- Manage profile settings

## 🛠 Technologies Used

**Core Framework**
- Google gemini-2.5-flash - LLM for agent intelligence
- Python 3.10+ - Primary language

**Key Libraries**
- `google-genai` - Gemini API client
- `python-dotenv` - Environment management
- `json` - Data serialization

**Architecture Patterns**
- **Multi-Agent System**: Specialized agents working together
- **Sequential Processing**: Goal → Curriculum → Resources → Schedule
- **Memory Bank**: User preferences and history
- **Session Management**: State tracking across workflow
- **Observability**: Logging, tracing, metrics

**Gemini API Key Limits (Free Tier)**
- 5 requests per minute  
- 100 requests per day  
- Free for testing and development  

