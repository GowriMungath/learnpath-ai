"""
Memory Bank
-----------
Stores user preferences, learning history, and patterns.
Enables personalization across sessions.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from utils.logger import log_agent_action


class MemoryBank:
    """
    Long-term memory storage for user preferences and learning patterns.
    """
    
    def __init__(self, memory_file: str = "memory/user_memory.json"):
        """
        Initialize the Memory Bank.
        
        Args:
            memory_file (str): Path to store memory data
        """
        self.memory_file = memory_file
        self._ensure_memory_directory()
        self.memory = self._load_memory()
    
    def _ensure_memory_directory(self):
        """Create memory directory if it doesn't exist"""
        memory_dir = os.path.dirname(self.memory_file)
        if memory_dir and not os.path.exists(memory_dir):
            os.makedirs(memory_dir)
    
    def _load_memory(self) -> dict:
        """Load memory from file"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading memory: {e}")
                return self._create_empty_memory()
        return self._create_empty_memory()
    
    def _create_empty_memory(self) -> dict:
        """Create empty memory structure"""
        return {
            "user_id": "default_user",
            "created_at": datetime.now().isoformat(),
            "preferences": {
                "learning_style": None,
                "preferred_time_commitment": None,
                "favorite_platforms": [],
                "completed_skills": []
            },
            "learning_history": [],
            "patterns": {
                "average_hours_per_week": 0,
                "preferred_session_length": 2,
                "completion_rate": 0,
                "favorite_resource_types": []
            },
            "notes": []
        }
    
    def _save_memory(self):
        """Save memory to file"""
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory, f, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")
    
    def store_preference(self, key: str, value: Any):
        """
        Store a user preference.
        
        Args:
            key (str): Preference key
            value: Preference value
        """
        self.memory["preferences"][key] = value
        self._save_memory()
        log_agent_action("MemoryBank", f"Preference stored: {key}")
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        Get a user preference.
        
        Args:
            key (str): Preference key
            default: Default value if not found
            
        Returns:
            Preference value or default
        """
        return self.memory["preferences"].get(key, default)
    
    def add_learning_history(self, session_data: Dict):
        """
        Add a completed learning session to history.
        
        Args:
            session_data (dict): Session information
        """
        history_entry = {
            "timestamp": datetime.now().isoformat(),
            "skill": session_data.get("skill"),
            "level": session_data.get("level"),
            "total_hours": session_data.get("total_hours", 0),
            "completed": session_data.get("completed", False)
        }
        
        self.memory["learning_history"].append(history_entry)
        
        # Update completed skills if finished
        if session_data.get("completed"):
            skill = session_data.get("skill")
            if skill and skill not in self.memory["preferences"]["completed_skills"]:
                self.memory["preferences"]["completed_skills"].append(skill)
        
        self._save_memory()
        log_agent_action("MemoryBank", "Learning history updated")
    
    def get_learning_history(self, limit: int = 10) -> List[Dict]:
        """
        Get recent learning history.
        
        Args:
            limit (int): Maximum number of entries
            
        Returns:
            list: Recent learning history
        """
        history = self.memory["learning_history"]
        return history[-limit:] if len(history) > limit else history
    
    def update_pattern(self, key: str, value: Any):
        """
        Update a learning pattern.
        
        Args:
            key (str): Pattern key
            value: Pattern value
        """
        self.memory["patterns"][key] = value
        self._save_memory()
    
    def get_pattern(self, key: str, default: Any = None) -> Any:
        """
        Get a learning pattern.
        
        Args:
            key (str): Pattern key
            default: Default value
            
        Returns:
            Pattern value or default
        """
        return self.memory["patterns"].get(key, default)
    
    def add_note(self, note: str, tags: List[str] = None):
        """
        Add a note to memory.
        
        Args:
            note (str): Note content
            tags (list): Tags for categorization
        """
        note_entry = {
            "timestamp": datetime.now().isoformat(),
            "content": note,
            "tags": tags or []
        }
        
        self.memory["notes"].append(note_entry)
        self._save_memory()
    
    def get_personalized_recommendations(self) -> Dict:
        """
        Generate personalized recommendations based on memory.
        
        Returns:
            dict: Personalized recommendations
        """
        prefs = self.memory["preferences"]
        patterns = self.memory["patterns"]
        history = self.memory["learning_history"]
        
        recommendations = {
            "suggested_time_commitment": patterns.get("average_hours_per_week", 10),
            "suggested_session_length": patterns.get("preferred_session_length", 2),
            "learning_style": prefs.get("learning_style", "mixed"),
            "avoid_platforms": [],  # Could track unsuccessful experiences
            "recommended_next_skills": self._suggest_next_skills(),
            "based_on_history": len(history) > 0
        }
        
        return recommendations
    
    def _suggest_next_skills(self) -> List[str]:
        """Suggest next skills based on completed skills"""
        completed = self.memory["preferences"]["completed_skills"]
        
        # Simple skill progression suggestions
        suggestions_map = {
            "Python": ["Data Science", "Web Development with Django", "Machine Learning"],
            "JavaScript": ["React", "Node.js", "TypeScript"],
            "HTML": ["CSS", "JavaScript", "Web Design"],
            "React": ["Next.js", "React Native", "TypeScript"],
            "Data Science": ["Machine Learning", "Deep Learning", "Big Data"]
        }
        
        suggestions = set()
        for skill in completed:
            if skill in suggestions_map:
                suggestions.update(suggestions_map[skill])
        
        # Remove already completed skills
        suggestions = suggestions - set(completed)
        
        return list(suggestions)
    
    def get_stats(self) -> Dict:
        """
        Get memory statistics.
        
        Returns:
            dict: Memory statistics
        """
        return {
            "total_learning_sessions": len(self.memory["learning_history"]),
            "completed_skills": len(self.memory["preferences"]["completed_skills"]),
            "skills": self.memory["preferences"]["completed_skills"],
            "notes_count": len(self.memory["notes"]),
            "average_hours_per_week": self.memory["patterns"]["average_hours_per_week"],
            "completion_rate": self.memory["patterns"]["completion_rate"]
        }
    
    def clear_memory(self):
        """Clear all memory (use with caution!)"""
        self.memory = self._create_empty_memory()
        self._save_memory()
        log_agent_action("MemoryBank", "Memory cleared")


# Test the memory bank
if __name__ == "__main__":
    print("=" * 60)
    print("MEMORY BANK - TEST")
    print("=" * 60)
    
    # Create memory bank
    memory = MemoryBank(memory_file="memory/test_memory.json")
    
    # Store preferences
    print("\n1️⃣ Storing preferences...")
    memory.store_preference("learning_style", "hands-on projects")
    memory.store_preference("preferred_time_commitment", 10)
    print("   ✅ Preferences stored")
    
    # Add learning history
    print("\n2️⃣ Adding learning history...")
    memory.add_learning_history({
        "skill": "Python",
        "level": "beginner",
        "total_hours": 100,
        "completed": True
    })
    memory.add_learning_history({
        "skill": "JavaScript",
        "level": "beginner",
        "total_hours": 50,
        "completed": False
    })
    print("   ✅ History added")
    
    # Update patterns
    print("\n3️⃣ Updating patterns...")
    memory.update_pattern("average_hours_per_week", 12)
    memory.update_pattern("completion_rate", 0.75)
    print("   ✅ Patterns updated")
    
    # Get recommendations
    print("\n4️⃣ Getting personalized recommendations...")
    recommendations = memory.get_personalized_recommendations()
    print(f"   Suggested time: {recommendations['suggested_time_commitment']} hrs/week")
    print(f"   Learning style: {recommendations['learning_style']}")
    print(f"   Next skills: {', '.join(recommendations['recommended_next_skills'][:3])}")
    
    # Get stats
    print("\n5️⃣ Memory statistics:")
    stats = memory.get_stats()
    print(f"   Total sessions: {stats['total_learning_sessions']}")
    print(f"   Completed skills: {stats['completed_skills']}")
    print(f"   Skills: {', '.join(stats['skills'])}")
    
    # Add note
    print("\n6️⃣ Adding note...")
    memory.add_note("Great progress on Python!", tags=["achievement", "python"])
    print("   ✅ Note added")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)