"""
Session Manager
---------------
Manages session state across multiple agent interactions.
Stores conversation context, intermediate results, and user data.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, Optional
from utils.logger import log_agent_action, log_milestone


class SessionManager:
    """
    Manages the state of a learning path creation session.
    Stores all data generated during the multi-agent workflow.
    """
    
    def __init__(self, session_file: str = "data/sessions.json"):
        """
        Initialize the Session Manager.
        
        Args:
            session_file (str): Path to store session data
        """
        self.session_file = session_file
        self._ensure_data_directory()
        self.sessions = self._load_sessions()
        self.current_session_id = None
        self.current_session = None
    
    def _ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        data_dir = os.path.dirname(self.session_file)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def _load_sessions(self) -> dict:
        """Load all sessions from file"""
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading sessions: {e}")
                return {}
        return {}
    
    def _save_sessions(self):
        """Save all sessions to file"""
        try:
            with open(self.session_file, 'w') as f:
                json.dump(self.sessions, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def create_session(self, user_id: str = "default_user") -> str:
        """
        Create a new session.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            str: Session ID
        """
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.current_session_id = session_id
        self.current_session = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "status": "active",
            "stage": "initialized",
            "data": {
                "goal": None,
                "curriculum": None,
                "resources": None,
                "schedule": None,
                "progress_id": None
            },
            "history": []
        }
        
        self.sessions[session_id] = self.current_session
        self._save_sessions()
        
        log_milestone(f"Session created: {session_id}")
        
        return session_id
    
    def load_session(self, session_id: str) -> Optional[Dict]:
        """
        Load an existing session.
        
        Args:
            session_id (str): Session ID to load
            
        Returns:
            dict: Session data or None if not found
        """
        if session_id in self.sessions:
            self.current_session_id = session_id
            self.current_session = self.sessions[session_id]
            log_agent_action("SessionManager", "Session loaded", {"session_id": session_id})
            return self.current_session
        return None
    
    def update_stage(self, stage: str):
        """
        Update the current stage of the workflow.
        
        Args:
            stage (str): Current stage (e.g., "goal_analysis", "curriculum_design")
        """
        if self.current_session:
            self.current_session["stage"] = stage
            self.current_session["updated_at"] = datetime.now().isoformat()
            self._save_sessions()
            log_agent_action("SessionManager", f"Stage updated to: {stage}")
    
    def store_goal(self, goal_data: Dict):
        """Store goal analysis results"""
        if self.current_session:
            self.current_session["data"]["goal"] = goal_data
            self.update_stage("goal_analyzed")
            self._add_to_history("Goal analyzed", goal_data)
    
    def store_curriculum(self, curriculum_data: Dict):
        """Store curriculum design results"""
        if self.current_session:
            self.current_session["data"]["curriculum"] = curriculum_data
            self.update_stage("curriculum_designed")
            self._add_to_history("Curriculum designed", {
                "modules": curriculum_data.get("total_modules"),
                "hours": curriculum_data.get("estimated_total_hours")
            })
    
    def store_resources(self, resources_data: Dict):
        """Store resource finding results"""
        if self.current_session:
            self.current_session["data"]["resources"] = resources_data
            self.update_stage("resources_found")
            self._add_to_history("Resources found", {
                "total_modules": resources_data.get("total_modules")
            })
    
    def store_schedule(self, schedule_data: Dict):
        """Store schedule building results"""
        if self.current_session:
            self.current_session["data"]["schedule"] = schedule_data
            self.update_stage("schedule_created")
            self._add_to_history("Schedule created", {
                "sessions_per_week": schedule_data.get("sessions_per_week")
            })
    
    def store_progress_id(self, progress_id: str):
        """Store progress tracking ID"""
        if self.current_session:
            self.current_session["data"]["progress_id"] = progress_id
            self.update_stage("tracking_initialized")
            self._add_to_history("Progress tracking initialized", {"id": progress_id})
    
    def _add_to_history(self, action: str, data: Any = None):
        """Add an action to session history"""
        if self.current_session:
            self.current_session["history"].append({
                "timestamp": datetime.now().isoformat(),
                "action": action,
                "data": data
            })
            self._save_sessions()
    
    def get_goal(self) -> Optional[Dict]:
        """Get stored goal data"""
        if self.current_session:
            return self.current_session["data"].get("goal")
        return None
    
    def get_curriculum(self) -> Optional[Dict]:
        """Get stored curriculum data"""
        if self.current_session:
            return self.current_session["data"].get("curriculum")
        return None
    
    def get_resources(self) -> Optional[Dict]:
        """Get stored resources data"""
        if self.current_session:
            return self.current_session["data"].get("resources")
        return None
    
    def get_schedule(self) -> Optional[Dict]:
        """Get stored schedule data"""
        if self.current_session:
            return self.current_session["data"].get("schedule")
        return None
    
    def get_progress_id(self) -> Optional[str]:
        """Get stored progress ID"""
        if self.current_session:
            return self.current_session["data"].get("progress_id")
        return None
    
    def complete_session(self):
        """Mark session as completed"""
        if self.current_session:
            self.current_session["status"] = "completed"
            self.current_session["completed_at"] = datetime.now().isoformat()
            self._save_sessions()
            log_milestone(f"Session completed: {self.current_session_id}")
    
    def get_session_summary(self) -> Dict:
        """
        Get a summary of the current session.
        
        Returns:
            dict: Session summary
        """
        if not self.current_session:
            return {"error": "No active session"}
        
        data = self.current_session["data"]
        
        return {
            "session_id": self.current_session["session_id"],
            "status": self.current_session["status"],
            "stage": self.current_session["stage"],
            "created_at": self.current_session["created_at"],
            "has_goal": data.get("goal") is not None,
            "has_curriculum": data.get("curriculum") is not None,
            "has_resources": data.get("resources") is not None,
            "has_schedule": data.get("schedule") is not None,
            "has_progress": data.get("progress_id") is not None,
            "history_entries": len(self.current_session.get("history", []))
        }
    
    def list_sessions(self) -> list:
        """
        List all sessions.
        
        Returns:
            list: List of session summaries
        """
        summaries = []
        for session_id, session in self.sessions.items():
            summaries.append({
                "session_id": session_id,
                "status": session.get("status"),
                "stage": session.get("stage"),
                "created_at": session.get("created_at"),
                "user_id": session.get("user_id")
            })
        return summaries


# Test the session manager
if __name__ == "__main__":
    print("=" * 60)
    print("SESSION MANAGER - TEST")
    print("=" * 60)
    
    # Create manager
    manager = SessionManager(session_file="data/test_sessions.json")
    
    # Create new session
    print("\n1️⃣ Creating new session...")
    session_id = manager.create_session(user_id="test_user")
    print(f"   Session ID: {session_id}")
    
    # Store data
    print("\n2️⃣ Storing mock data...")
    manager.store_goal({
        "skill": "Python",
        "level": "beginner",
        "time_commitment": 10
    })
    print("   ✅ Goal stored")
    
    manager.store_curriculum({
        "skill": "Python",
        "total_modules": 4,
        "estimated_total_hours": 100
    })
    print("   ✅ Curriculum stored")
    
    # Get summary
    print("\n3️⃣ Session summary:")
    summary = manager.get_session_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    # Retrieve data
    print("\n4️⃣ Retrieving stored goal:")
    goal = manager.get_goal()
    print(f"   Skill: {goal.get('skill')}")
    print(f"   Level: {goal.get('level')}")
    
    # List all sessions
    print("\n5️⃣ All sessions:")
    sessions = manager.list_sessions()
    for sess in sessions:
        print(f"   - {sess['session_id']}: {sess['stage']}")
    
    # Complete session
    print("\n6️⃣ Completing session...")
    manager.complete_session()
    print("   ✅ Session marked as completed")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)