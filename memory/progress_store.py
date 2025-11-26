"""
Progress Store
--------------
Dedicated storage module for tracking learning progress.
Separates progress data management from tracking logic.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from utils.logger import log_agent_action


class ProgressStore:
    """
    Manages storage and retrieval of progress data.
    Tracks modules, topics, study sessions, and achievements.
    """
    
    def __init__(self, store_file: str = "data/progress_store.json"):
        """
        Initialize progress store.
        
        Args:
            store_file (str): File to store progress data
        """
        self.store_file = store_file
        self._ensure_directory()
        self.store = self._load_store()
    
    def _ensure_directory(self):
        """Create directory if needed"""
        directory = os.path.dirname(self.store_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def _load_store(self) -> Dict:
        """Load progress store from file"""
        if os.path.exists(self.store_file):
            try:
                with open(self.store_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading progress store: {e}")
                return {}
        return {}
    
    def _save_store(self):
        """Save progress store to file"""
        try:
            with open(self.store_file, 'w') as f:
                json.dump(self.store, f, indent=2)
        except Exception as e:
            print(f"Error saving progress store: {e}")
    
    # Module Progress Methods
    
    def create_module_progress(self, progress_id: str, module_data: Dict) -> bool:
        """
        Create progress tracking for a module.
        
        Args:
            progress_id (str): Progress tracking ID
            module_data (dict): Module information
            
        Returns:
            bool: Success status
        """
        try:
            if progress_id not in self.store:
                self.store[progress_id] = {
                    "created_at": datetime.now().isoformat(),
                    "modules": {},
                    "sessions": [],
                    "achievements": []
                }
            
            module_id = f"module_{module_data.get('module_number')}"
            
            self.store[progress_id]["modules"][module_id] = {
                "module_number": module_data.get("module_number"),
                "title": module_data.get("title"),
                "status": "not_started",
                "progress_percentage": 0,
                "start_date": None,
                "completion_date": None,
                "time_spent_hours": 0,
                "topics": {},
                "notes": [],
                "last_activity": None
            }
            
            # Initialize topics
            for topic in module_data.get("topics", []):
                topic_id = self._sanitize_key(topic.get("topic"))
                self.store[progress_id]["modules"][module_id]["topics"][topic_id] = {
                    "name": topic.get("topic"),
                    "status": "not_started",
                    "completion_date": None,
                    "time_spent_hours": 0,
                    "notes": []
                }
            
            self._save_store()
            log_agent_action("ProgressStore", f"Module progress created: {module_id}")
            return True
            
        except Exception as e:
            print(f"Error creating module progress: {e}")
            return False
    
    def update_module_status(self, progress_id: str, module_number: int, status: str) -> bool:
        """
        Update module status.
        
        Args:
            progress_id (str): Progress tracking ID
            module_number (int): Module number
            status (str): New status (not_started/in_progress/completed/paused)
            
        Returns:
            bool: Success status
        """
        try:
            module_id = f"module_{module_number}"
            
            if progress_id in self.store and module_id in self.store[progress_id]["modules"]:
                module = self.store[progress_id]["modules"][module_id]
                old_status = module["status"]
                module["status"] = status
                module["last_activity"] = datetime.now().isoformat()
                
                # Set timestamps
                if status == "in_progress" and old_status == "not_started":
                    module["start_date"] = datetime.now().isoformat()
                elif status == "completed":
                    module["completion_date"] = datetime.now().isoformat()
                    module["progress_percentage"] = 100
                
                self._save_store()
                log_agent_action("ProgressStore", f"Module {module_number} status: {status}")
                return True
            
            return False
            
        except Exception as e:
            print(f"Error updating module status: {e}")
            return False
    
    def update_topic_status(
        self,
        progress_id: str,
        module_number: int,
        topic_name: str,
        status: str
    ) -> bool:
        """
        Update topic status within a module.
        
        Args:
            progress_id (str): Progress tracking ID
            module_number (int): Module number
            topic_name (str): Topic name
            status (str): New status
            
        Returns:
            bool: Success status
        """
        try:
            module_id = f"module_{module_number}"
            topic_id = self._sanitize_key(topic_name)
            
            if (progress_id in self.store and 
                module_id in self.store[progress_id]["modules"] and
                topic_id in self.store[progress_id]["modules"][module_id]["topics"]):
                
                topic = self.store[progress_id]["modules"][module_id]["topics"][topic_id]
                topic["status"] = status
                
                if status == "completed":
                    topic["completion_date"] = datetime.now().isoformat()
                
                # Update module progress percentage
                self._update_module_progress_percentage(progress_id, module_number)
                
                self._save_store()
                log_agent_action("ProgressStore", f"Topic '{topic_name}' status: {status}")
                return True
            
            return False
            
        except Exception as e:
            print(f"Error updating topic status: {e}")
            return False
    
    def _update_module_progress_percentage(self, progress_id: str, module_number: int):
        """Calculate and update module progress percentage"""
        module_id = f"module_{module_number}"
        module = self.store[progress_id]["modules"][module_id]
        
        topics = module["topics"]
        if not topics:
            return
        
        completed = sum(1 for t in topics.values() if t["status"] == "completed")
        total = len(topics)
        percentage = (completed / total) * 100 if total > 0 else 0
        
        module["progress_percentage"] = round(percentage, 1)
        
        # Auto-update module status based on progress
        if percentage == 100 and module["status"] != "completed":
            module["status"] = "completed"
            module["completion_date"] = datetime.now().isoformat()
        elif percentage > 0 and module["status"] == "not_started":
            module["status"] = "in_progress"
            module["start_date"] = datetime.now().isoformat()
    
    # Session Tracking Methods
    
    def log_study_session(
        self,
        progress_id: str,
        module_number: int,
        duration_hours: float,
        topics_covered: List[str] = None,
        notes: str = None
    ) -> bool:
        """
        Log a study session.
        
        Args:
            progress_id (str): Progress tracking ID
            module_number (int): Module studied
            duration_hours (float): Session duration
            topics_covered (list): Topics studied (optional)
            notes (str): Session notes (optional)
            
        Returns:
            bool: Success status
        """
        try:
            session = {
                "timestamp": datetime.now().isoformat(),
                "module_number": module_number,
                "duration_hours": duration_hours,
                "topics_covered": topics_covered or [],
                "notes": notes
            }
            
            if progress_id not in self.store:
                self.store[progress_id] = {
                    "created_at": datetime.now().isoformat(),
                    "modules": {},
                    "sessions": [],
                    "achievements": []
                }
            
            self.store[progress_id]["sessions"].append(session)
            
            # Update module time spent
            module_id = f"module_{module_number}"
            if module_id in self.store[progress_id]["modules"]:
                module = self.store[progress_id]["modules"][module_id]
                module["time_spent_hours"] += duration_hours
                module["last_activity"] = datetime.now().isoformat()
                
                # Update module status if needed
                if module["status"] == "not_started":
                    module["status"] = "in_progress"
                    module["start_date"] = datetime.now().isoformat()
            
            self._save_store()
            log_agent_action("ProgressStore", f"Session logged: {duration_hours}h")
            return True
            
        except Exception as e:
            print(f"Error logging session: {e}")
            return False
    
    def get_study_sessions(
        self,
        progress_id: str,
        module_number: int = None,
        limit: int = None
    ) -> List[Dict]:
        """
        Get study sessions.
        
        Args:
            progress_id (str): Progress tracking ID
            module_number (int): Filter by module (optional)
            limit (int): Limit results (optional)
            
        Returns:
            list: List of sessions
        """
        if progress_id not in self.store:
            return []
        
        sessions = self.store[progress_id]["sessions"]
        
        # Filter by module if specified
        if module_number is not None:
            sessions = [s for s in sessions if s.get("module_number") == module_number]
        
        # Sort by timestamp (newest first)
        sessions = sorted(sessions, key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Limit results
        if limit:
            sessions = sessions[:limit]
        
        return sessions
    
    # Statistics Methods
    
    def get_module_statistics(self, progress_id: str, module_number: int) -> Optional[Dict]:
        """
        Get statistics for a specific module.
        
        Args:
            progress_id (str): Progress tracking ID
            module_number (int): Module number
            
        Returns:
            dict: Module statistics or None
        """
        module_id = f"module_{module_number}"
        
        if (progress_id not in self.store or 
            module_id not in self.store[progress_id]["modules"]):
            return None
        
        module = self.store[progress_id]["modules"][module_id]
        topics = module["topics"]
        
        completed_topics = sum(1 for t in topics.values() if t["status"] == "completed")
        total_topics = len(topics)
        
        return {
            "module_number": module_number,
            "title": module["title"],
            "status": module["status"],
            "progress_percentage": module["progress_percentage"],
            "topics_completed": f"{completed_topics}/{total_topics}",
            "time_spent_hours": module["time_spent_hours"],
            "start_date": module["start_date"],
            "completion_date": module["completion_date"],
            "last_activity": module["last_activity"]
        }
    
    def get_overall_statistics(self, progress_id: str) -> Dict:
        """
        Get overall learning statistics.
        
        Args:
            progress_id (str): Progress tracking ID
            
        Returns:
            dict: Overall statistics
        """
        if progress_id not in self.store:
            return {
                "error": "Progress ID not found"
            }
        
        data = self.store[progress_id]
        modules = data["modules"]
        sessions = data["sessions"]
        
        # Module statistics
        total_modules = len(modules)
        completed_modules = sum(1 for m in modules.values() if m["status"] == "completed")
        in_progress_modules = sum(1 for m in modules.values() if m["status"] == "in_progress")
        
        # Topic statistics
        total_topics = sum(len(m["topics"]) for m in modules.values())
        completed_topics = sum(
            sum(1 for t in m["topics"].values() if t["status"] == "completed")
            for m in modules.values()
        )
        
        # Time statistics
        total_hours = sum(s["duration_hours"] for s in sessions)
        average_session_length = total_hours / len(sessions) if sessions else 0
        
        # Streak calculation
        current_streak = self._calculate_current_streak(sessions)
        longest_streak = self._calculate_longest_streak(sessions)
        
        return {
            "modules": {
                "total": total_modules,
                "completed": completed_modules,
                "in_progress": in_progress_modules,
                "not_started": total_modules - completed_modules - in_progress_modules
            },
            "topics": {
                "total": total_topics,
                "completed": completed_topics,
                "completion_rate": round((completed_topics / total_topics * 100), 1) if total_topics > 0 else 0
            },
            "time": {
                "total_hours": round(total_hours, 1),
                "total_sessions": len(sessions),
                "average_session_length": round(average_session_length, 1)
            },
            "streaks": {
                "current_days": current_streak,
                "longest_days": longest_streak
            }
        }
    
    def _calculate_current_streak(self, sessions: List[Dict]) -> int:
        """Calculate current study streak in days"""
        if not sessions:
            return 0
        
        # Sort sessions by date
        sorted_sessions = sorted(sessions, key=lambda x: x.get("timestamp", ""))
        
        # Get unique study dates
        dates = set()
        for session in sorted_sessions:
            timestamp = session.get("timestamp", "")
            if timestamp:
                date = datetime.fromisoformat(timestamp).date()
                dates.add(date)
        
        if not dates:
            return 0
        
        # Check streak from today backwards
        today = datetime.now().date()
        streak = 0
        
        for i in range(len(dates)):
            check_date = today - timedelta(days=i)
            if check_date in dates:
                streak += 1
            else:
                break
        
        return streak
    
    def _calculate_longest_streak(self, sessions: List[Dict]) -> int:
        """Calculate longest study streak in days"""
        if not sessions:
            return 0
        
        # Get unique study dates
        dates = set()
        for session in sessions:
            timestamp = session.get("timestamp", "")
            if timestamp:
                date = datetime.fromisoformat(timestamp).date()
                dates.add(date)
        
        if not dates:
            return 0
        
        # Sort dates
        sorted_dates = sorted(dates)
        
        longest_streak = 1
        current_streak = 1
        
        for i in range(1, len(sorted_dates)):
            # Check if consecutive days
            if (sorted_dates[i] - sorted_dates[i-1]).days == 1:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 1
        
        return longest_streak
    
    # Achievement Methods
    
    def add_achievement(self, progress_id: str, achievement: Dict) -> bool:
        """
        Add an achievement.
        
        Args:
            progress_id (str): Progress tracking ID
            achievement (dict): Achievement data
            
        Returns:
            bool: Success status
        """
        try:
            if progress_id not in self.store:
                self.store[progress_id] = {
                    "created_at": datetime.now().isoformat(),
                    "modules": {},
                    "sessions": [],
                    "achievements": []
                }
            
            achievement["earned_at"] = datetime.now().isoformat()
            self.store[progress_id]["achievements"].append(achievement)
            
            self._save_store()
            log_agent_action("ProgressStore", f"Achievement earned: {achievement.get('title')}")
            return True
            
        except Exception as e:
            print(f"Error adding achievement: {e}")
            return False
    
    def get_achievements(self, progress_id: str) -> List[Dict]:
        """Get all achievements"""
        if progress_id not in self.store:
            return []
        return self.store[progress_id].get("achievements", [])
    
    # Utility Methods
    
    def _sanitize_key(self, text: str) -> str:
        """Sanitize text to use as dictionary key"""
        return text.lower().replace(' ', '_').replace('-', '_')
    
    def get_progress_summary(self, progress_id: str) -> str:
        """
        Get formatted progress summary.
        
        Args:
            progress_id (str): Progress tracking ID
            
        Returns:
            str: Formatted summary
        """
        stats = self.get_overall_statistics(progress_id)
        
        if stats.get("error"):
            return f"❌ {stats['error']}"
        
        summary = f"\n📊 PROGRESS SUMMARY\n"
        summary += "=" * 60 + "\n\n"
        
        # Modules
        modules = stats["modules"]
        summary += f"📚 Modules:\n"
        summary += f"   Total: {modules['total']}\n"
        summary += f"   Completed: {modules['completed']}\n"
        summary += f"   In Progress: {modules['in_progress']}\n"
        summary += f"   Not Started: {modules['not_started']}\n\n"
        
        # Topics
        topics = stats["topics"]
        summary += f"📖 Topics:\n"
        summary += f"   Completed: {topics['completed']}/{topics['total']}\n"
        summary += f"   Completion Rate: {topics['completion_rate']}%\n\n"
        
        # Time
        time = stats["time"]
        summary += f"⏱️  Time:\n"
        summary += f"   Total Hours: {time['total_hours']}\n"
        summary += f"   Sessions: {time['total_sessions']}\n"
        summary += f"   Avg Session: {time['average_session_length']}h\n\n"
        
        # Streaks
        streaks = stats["streaks"]
        summary += f"🔥 Streaks:\n"
        summary += f"   Current: {streaks['current_days']} days\n"
        summary += f"   Longest: {streaks['longest_days']} days\n"
        
        return summary


# Test the progress store
if __name__ == "__main__":
    print("=" * 60)
    print("PROGRESS STORE - TEST")
    print("=" * 60)
    
    # Create store
    store = ProgressStore(store_file="data/test_progress_store.json")
    
    progress_id = "test_progress_001"
    
    # Create module progress
    print("\n1️⃣ Creating module progress...")
    test_module = {
        "module_number": 1,
        "title": "Python Basics",
        "topics": [
            {"topic": "Variables"},
            {"topic": "Control Flow"},
            {"topic": "Functions"}
        ]
    }
    store.create_module_progress(progress_id, test_module)
    print("   ✅ Module progress created")
    
    # Log sessions
    print("\n2️⃣ Logging study sessions...")
    store.log_study_session(progress_id, 1, 2.5, ["Variables"], "Learned about data types")
    store.log_study_session(progress_id, 1, 1.5, ["Control Flow"], "Practiced if/else")
    print("   ✅ Sessions logged")
    
    # Update topic status
    print("\n3️⃣ Updating topic status...")
    store.update_topic_status(progress_id, 1, "Variables", "completed")
    print("   ✅ Topic marked complete")
    
    # Get module statistics
    print("\n4️⃣ Module statistics:")
    mod_stats = store.get_module_statistics(progress_id, 1)
    print(f"   Status: {mod_stats['status']}")
    print(f"   Progress: {mod_stats['progress_percentage']}%")
    print(f"   Time: {mod_stats['time_spent_hours']}h")
    
    # Get overall statistics
    print("\n5️⃣ Overall progress:")
    print(store.get_progress_summary(progress_id))
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)