# LearnPath AI - Complete Project Guide

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Features](#features)
6. [Setup & Installation](#setup--installation)
7. [Running the Project](#running-the-project)
8. [API Endpoints](#api-endpoints)
9. [Frontend Components](#frontend-components)
10. [Database Models](#database-models)
11. [AI Agents](#ai-agents)
12. [CRUD Operations](#crud-operations)
13. [Security](#security)
14. [Deployment](#deployment)

---

## Project Overview

**LearnPath AI** is a full-stack AI-powered learning path generator that creates personalized educational curricula for any subject. Users can register, create learning paths, and receive AI-generated curricula, resources, and study schedules.

**Key Capabilities:**
- User authentication with JWT
- AI-powered learning path generation using Google Gemini API
- Comprehensive curriculum design with modules and topics
- Resource curation and recommendations
- Personalized study schedule generation
- Full CRUD operations for learning paths
- MongoDB data persistence

---

## Architecture

### High-Level Flow
```
User (React Frontend)
    ↓
Express API Server (Node.js)
    ↓
Python AI Agents (Goal Analyzer, Curriculum Designer, Resource Finder, Schedule Builder)
    ↓
Google Gemini API
    ↓
MongoDB Database
```

### Components
1. **Frontend**: React + Tailwind CSS (Port 3000)
2. **Backend**: Node.js + Express (Port 5001)
3. **Database**: MongoDB Atlas
4. **AI**: Python agents with Google Gemini 2.5 Flash API
5. **Authentication**: JWT tokens

---

## Technology Stack

### Frontend
- **React 19** - UI framework
- **React Router** - Client-side routing
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

### Backend
- **Node.js** - Runtime
- **Express.js** - Web framework
- **MongoDB** - Database
- **Mongoose** - ODM
- **JWT** - Authentication
- **bcryptjs** - Password hashing
- **dotenv** - Environment variables

### AI/Python
- **Python 3** - Language
- **Google Generative AI** - Gemini API client
- **python-dotenv** - Environment variables

---

## Project Structure

```
learnpath-ai/
├── backend/                          # Node.js API Server
│   ├── config/
│   │   └── db.js                    # MongoDB connection
│   ├── controllers/
│   │   └── learningPathController.js # CRUD logic
│   │   └── authController.js        # Auth logic
│   ├── middleware/
│   │   └── auth.js                  # JWT verification
│   ├── models/
│   │   ├── User.js                  # User schema
│   │   └── LearningPath.js          # Learning path schema
│   ├── routes/
│   │   ├── authRoutes.js            # Auth endpoints
│   │   └── learningPathRoutes.js    # Learning path endpoints
│   ├── services/
│   │   └── pythonBridge.js          # Python agent orchestration
│   ├── server.js                    # Main server file
│   ├── .env                         # Environment variables
│   └── package.json                 # Dependencies
│
├── frontend/                         # React Application
│   ├── src/
│   │   ├── components/
│   │   │   ├── Auth/
│   │   │   │   ├── Login.jsx
│   │   │   │   └── Register.jsx
│   │   │   ├── Dashboard/
│   │   │   │   ├── Dashboard.jsx
│   │   │   │   ├── PathCard.jsx     # Learning path card with Edit/Delete
│   │   │   │   └── StatsCard.jsx
│   │   │   ├── Layout/
│   │   │   │   └── Navbar.jsx
│   │   │   └── LearningPath/
│   │   │       ├── CreatePath.jsx
│   │   │       ├── PathDetails.jsx  # Path details with Edit/Delete
│   │   │       ├── EditPathModal.jsx # NEW - Edit modal
│   │   │       └── DeleteConfirmModal.jsx # NEW - Delete modal
│   │   ├── context/
│   │   │   └── AuthContext.jsx      # Auth state management
│   │   ├── hooks/
│   │   │   └── useLearningPath.js   # NEW - CRUD hook
│   │   ├── services/
│   │   │   ├── api.js               # Axios instance
│   │   │   └── auth.js              # Auth API calls
│   │   ├── App.js                   # Main app component
│   │   └── index.css                # Global styles
│   ├── tailwind.config.js           # Tailwind configuration
│   ├── postcss.config.js            # PostCSS configuration
│   └── package.json                 # Dependencies
│
├── agents/                           # Python AI Agents
│   ├── goal_analyzer.py             # Analyzes learning goals
│   ├── curriculum_designer.py       # Designs curricula
│   ├── resource_finder.py           # Finds resources
│   ├── schedule_builder.py          # Creates schedules
│   └── progress_tracker.py          # Tracks progress
│
├── tools/                            # Supporting tools
│   ├── difficulty_estimator.py      # Estimates difficulty
│   ├── resource_scorer.py           # Scores resources
│   └── time_calculator.py           # Calculates time
│
├── utils/                            # Utilities
│   ├── logger.py                    # Logging
│   └── observability.py             # Tracing
│
├── memory/                           # Memory management
│   ├── memory_bank.py
│   ├── user_profile.py
│   ├── progress_store.py
│   └── learning_paths.py
│
├── agent_runner.py                  # Python agent entry point
├── requirements.txt                 # Python dependencies
├── .env                             # Root environment variables
└── PROJECT_GUIDE.md                 # This file
```

---

## Features

### ✅ User Authentication
- User registration with email and password
- Secure login with JWT tokens
- Password hashing with bcryptjs
- Protected routes
- User profile management

### ✅ Learning Path Creation
- AI-powered goal analysis
- Automatic curriculum generation (4-8 modules)
- Resource curation with quality scoring
- Personalized study schedule generation
- Support for any subject/skill

### ✅ CRUD Operations
- **Create**: Generate new learning paths with AI
- **Read**: View all paths or specific path details
- **Update**: Edit title, description, status, tags
- **Delete**: Remove learning paths with confirmation

### ✅ Dashboard
- View all user's learning paths
- Progress tracking
- Statistics (total paths, active paths, completed paths)
- Quick access to create new paths

### ✅ Learning Path Details
- Complete curriculum with modules and topics
- Learning objectives for each topic
- Milestone projects
- Resource recommendations
- Weekly study schedule
- Progress tracking

---

## Setup & Installation

### Prerequisites
- Node.js (v14+)
- Python 3.8+
- MongoDB Atlas account
- Google Gemini API key

### Backend Setup

1. **Install dependencies**:
```bash
cd backend
npm install
```

2. **Create `.env` file**:
```
PORT=5001
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_super_secret_key
NODE_ENV=development
GEMINI_API_KEY=your_gemini_api_key
PYTHON_PATH=python3
```

3. **Start backend**:
```bash
npm run dev
```

### Frontend Setup

1. **Install dependencies**:
```bash
cd frontend
npm install
```

2. **Install Tailwind CSS**:
```bash
npm install -D tailwindcss@^3.4.0 postcss autoprefixer
npx tailwindcss init -p
```

3. **Start frontend**:
```bash
npm start
```

### Python Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Create `.env` file** (in root):
```
GEMINI_API_KEY=your_gemini_api_key
```

---

## Running the Project

### Terminal 1 - Backend
```bash
cd backend
npm run dev
# Server runs on http://localhost:5001
```

### Terminal 2 - Frontend
```bash
cd frontend
npm start
# App opens on http://localhost:3000
```

### Access the Application
1. Open `http://localhost:3000`
2. Register a new account
3. Login with your credentials
4. Create a learning path
5. View, edit, or delete paths

---

## API Endpoints

### Authentication
```
POST   /api/auth/register          # Register new user
POST   /api/auth/login             # Login user
GET    /api/auth/profile           # Get user profile (protected)
PUT    /api/auth/profile           # Update profile (protected)
```

### Learning Paths
```
POST   /api/learning-paths         # Create new path (protected)
GET    /api/learning-paths         # Get all user's paths (protected)
GET    /api/learning-paths/:id     # Get specific path (protected)
PUT    /api/learning-paths/:id     # Update path (protected)
DELETE /api/learning-paths/:id     # Delete path (protected)
```

### Request/Response Examples

**Create Learning Path**:
```json
POST /api/learning-paths
{
  "goal": "Python",
  "currentLevel": "beginner",
  "timeAvailable": 8,
  "learningStyle": "visual",
  "availableHours": 2,
  "title": "Learn Python",
  "tags": ["python", "programming"]
}

Response: 201 Created
{
  "_id": "path_id",
  "title": "Learn Python",
  "curriculum": [...],
  "resources": [...],
  "schedule": {...},
  "status": "active"
}
```

**Update Learning Path**:
```json
PUT /api/learning-paths/:id
{
  "title": "Advanced Python",
  "status": "paused",
  "tags": ["python", "advanced"]
}

Response: 200 OK
{
  "message": "Learning path updated successfully",
  "data": {...}
}
```

**Delete Learning Path**:
```json
DELETE /api/learning-paths/:id

Response: 200 OK
{
  "message": "Learning path deleted successfully",
  "id": "path_id"
}
```

---

## Frontend Components

### Authentication Components
- **Login.jsx** - User login form
- **Register.jsx** - User registration form

### Dashboard Components
- **Dashboard.jsx** - Main dashboard with stats and path list
- **PathCard.jsx** - Individual learning path card with Edit/Delete buttons
- **StatsCard.jsx** - Statistics display card

### Learning Path Components
- **CreatePath.jsx** - Form to create new learning path
- **PathDetails.jsx** - Detailed view of learning path with Edit/Delete buttons
- **EditPathModal.jsx** - Modal for editing path details (NEW)
- **DeleteConfirmModal.jsx** - Modal for confirming deletion (NEW)

### Layout Components
- **Navbar.jsx** - Navigation bar with user menu

### Custom Hooks
- **useLearningPath.js** - Hook for update/delete operations (NEW)

---

## Database Models

### User Schema
```javascript
{
  name: String,
  email: String (unique),
  password: String (hashed),
  learningPreferences: {
    learningStyle: String,
    dailyStudyTime: Number,
    preferredDifficulty: String,
    interests: [String]
  },
  statistics: {
    totalPathsCreated: Number,
    totalPathsCompleted: Number,
    totalStudyHours: Number,
    currentStreak: Number
  },
  createdAt: Date,
  updatedAt: Date
}
```

### Learning Path Schema
```javascript
{
  user: ObjectId (ref: User),
  title: String,
  description: String,
  goalAnalysis: Object,
  curriculum: Array,
  resources: Array,
  schedule: Object,
  progress: {
    completedModules: [Number],
    currentModule: Number,
    completionPercentage: Number
  },
  status: String (enum: draft, active, paused, completed, archived),
  tags: [String],
  createdAt: Date,
  updatedAt: Date
}
```

---

## AI Agents

### 1. Goal Analyzer
**Purpose**: Analyzes user's learning goal and extracts key information

**Input**: User's goal description, current level, time available

**Output**: 
```json
{
  "skill": "Python",
  "level": "beginner",
  "motivation": "Career change",
  "specific_interests": ["data analysis", "automation"],
  "needs_clarification": false
}
```

### 2. Curriculum Designer
**Purpose**: Creates comprehensive learning curriculum

**Input**: Goal analysis data

**Output**: 
```json
{
  "skill": "Python",
  "total_modules": 8,
  "estimated_total_hours": 100,
  "modules": [
    {
      "module_number": 1,
      "title": "Python Fundamentals",
      "description": "...",
      "estimated_hours": 15,
      "topics": [...],
      "milestone_project": "..."
    }
  ]
}
```

### 3. Resource Finder
**Purpose**: Finds and curates learning resources

**Input**: Curriculum data, learning style

**Output**: 
```json
{
  "resources": [
    {
      "title": "Python Tutorial",
      "source": "W3Schools",
      "type": "tutorial",
      "difficulty": "beginner",
      "is_free": true,
      "quality_score": 9
    }
  ]
}
```

### 4. Schedule Builder
**Purpose**: Creates personalized weekly study schedule

**Input**: Curriculum, available hours, preferred days

**Output**: 
```json
{
  "weekly_hours": 10,
  "sessions_per_week": 5,
  "schedule": [
    {
      "day": "Monday",
      "sessions": [
        {
          "time": "evening",
          "duration_hours": 2,
          "activity": "Learn Python Fundamentals",
          "type": "learning"
        }
      ]
    }
  ]
}
```

---

## CRUD Operations

### Create Learning Path
**Frontend**: Click "Create New Path" button
**Backend**: POST /api/learning-paths
**Process**: 
1. User fills form with goal, level, time, style
2. Backend calls Python agents in sequence
3. AI generates curriculum, resources, schedule
4. Data saved to MongoDB
5. Path displayed in dashboard

### Read Learning Paths
**Frontend**: Dashboard displays all paths
**Backend**: GET /api/learning-paths
**Process**:
1. Fetch all paths for authenticated user
2. Display in grid with stats
3. Click path to view details

### Update Learning Path
**Frontend**: Click "Edit" button on path card
**Backend**: PUT /api/learning-paths/:id
**Process**:
1. EditPathModal opens with prefilled data
2. User modifies title, description, status, tags
3. Submit form
4. Backend validates and updates
5. Dashboard refreshes with new data

**Allowed Fields**: title, description, status, tags, progress

### Delete Learning Path
**Frontend**: Click "Delete" button on path card
**Backend**: DELETE /api/learning-paths/:id
**Process**:
1. DeleteConfirmModal opens with warning
2. User confirms deletion
3. Backend deletes path and updates user stats
4. Dashboard refreshes and path removed

---

## Security

### Authentication
- JWT tokens issued on login
- Tokens stored in localStorage
- Tokens sent in Authorization header
- Token expiration: 30 days

### Authorization
- All routes protected with JWT middleware
- Owner verification on update/delete
- 403 Forbidden if not owner
- 401 Unauthorized if no token

### Password Security
- Passwords hashed with bcryptjs (salt rounds: 10)
- Never stored in plain text
- Compared using bcryptjs.compare()

### Input Validation
- Backend validates all inputs
- Status enum validation
- Field type checking
- Error messages don't leak sensitive info

### CORS
- Enabled for frontend origin
- Credentials allowed

---

## Deployment

### Backend Deployment (Heroku/Render)
1. Create account on Heroku or Render
2. Connect GitHub repository
3. Set environment variables
4. Deploy

### Frontend Deployment (Vercel/Netlify)
1. Create account on Vercel or Netlify
2. Connect GitHub repository
3. Set build command: `npm run build`
4. Deploy

### Environment Variables
**Backend**:
- PORT
- MONGODB_URI
- JWT_SECRET
- NODE_ENV
- GEMINI_API_KEY
- PYTHON_PATH

**Frontend**:
- REACT_APP_API_URL (if needed)

---

## Common Issues & Solutions

### Issue: "Module not found" errors
**Solution**: Check import paths are correct
- EditPathModal and DeleteConfirmModal are in `components/LearningPath/`
- Import from `../LearningPath/` in PathCard

### Issue: API returns 401 Unauthorized
**Solution**: Check JWT token
- Token must be in localStorage
- Token must be valid and not expired
- Token must be sent in Authorization header

### Issue: "Not authorized to update/delete"
**Solution**: Only owners can modify paths
- Verify you're logged in as the path owner
- Check user ID matches path owner ID

### Issue: Python agents not running
**Solution**: Check Python setup
- Python 3 installed
- requirements.txt installed
- GEMINI_API_KEY set in .env
- agent_runner.py in root directory

### Issue: Gemini API errors
**Solution**: Check API key and quota
- API key is valid
- API key has sufficient quota
- Model name is correct (gemini-2.5-flash)

---

## Development Workflow

1. **Start Backend**: `cd backend && npm run dev`
2. **Start Frontend**: `cd frontend && npm start`
3. **Make Changes**: Edit files in components/pages
4. **Test**: Use browser dev tools and API testing tools
5. **Commit**: `git add . && git commit -m "message"`
6. **Push**: `git push origin main`

---

## Testing Checklist

- [ ] User registration works
- [ ] User login works
- [ ] Create learning path works
- [ ] View learning paths works
- [ ] Edit learning path works
- [ ] Delete learning path works
- [ ] Update user statistics works
- [ ] Error handling works
- [ ] Loading states show
- [ ] Success messages display
- [ ] Mobile responsive
- [ ] All API endpoints work

---

## Next Steps

1. Test all CRUD operations
2. Deploy to production
3. Monitor for errors
4. Gather user feedback
5. Add new features:
   - Progress tracking
   - User analytics
   - Social sharing
   - Mobile app
   - Advanced filtering

---

## Support & Resources

- **MongoDB**: https://docs.mongodb.com/
- **Express**: https://expressjs.com/
- **React**: https://react.dev/
- **Tailwind CSS**: https://tailwindcss.com/
- **Google Gemini API**: https://ai.google.dev/
- **JWT**: https://jwt.io/

---

**Last Updated**: February 2026
**Status**: Production Ready ✅
