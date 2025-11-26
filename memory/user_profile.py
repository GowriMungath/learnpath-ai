"""
User Profile Storage
--------------------
Enhanced user profile management with detailed preferences and history.
Extends the Memory Bank with profile-specific functionality.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from utils.logger import log_agent_action


class UserProfile:
    """
    Detailed user profile with learning preferences and personalization data.
    """
    
    def __init__(self, user_id: str = "default_user", profile_dir: str = "memory/profiles"):
        """
        Initialize user profile.
        
        Args:
            user_id (str): User identifier
            profile_dir (str): Directory to store profiles
        """
        self.user_id = user_id
        self.profile_dir = profile_dir
        self.profile_file = os.path.join(profile_dir, f"{user_id}.json")
        self._ensure_profile_directory()
        self.profile = self._load_profile()
    
    def _ensure_profile_directory(self):
        """Create profile directory if needed"""
        if not os.path.exists(self.profile_dir):
            os.makedirs(self.profile_dir)
    
    def _load_profile(self) -> Dict:
        """Load user profile from file"""
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading profile: {e}")
                return self._create_new_profile()
        return self._create_new_profile()
    
    def _create_new_profile(self) -> Dict:
        """Create new user profile structure"""
        return {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "personal_info": {
                "display_name": None,
                "timezone": None,
                "language": "en"
            },
            "learning_preferences": {
                "learning_style": None,  # visual/auditory/kinesthetic/reading/mixed
                "preferred_time_commitment": 10,  # hours per week
                "preferred_session_length": 2,  # hours per session
                "preferred_study_times": [],  # e.g., ["morning", "evening"]
                "preferred_days": ["Monday", "Wednesday", "Friday"],
                "difficulty_preference": "progressive",  # easy/moderate/challenging/progressive
                "pace_preference": "steady"  # slow/steady/fast/intensive
            },
            "content_preferences": {
                "favorite_platforms": [],
                "preferred_content_types": [],  # video/text/interactive/projects
                "language_preference": "en",
                "avoid_platforms": []
            },
            "goals": {
                "current_goals": [],
                "completed_goals": [],
                "long_term_goals": []
            },
            "skills": {
                "learning": [],  # Currently learning
                "completed": [],  # Mastered skills
                "interested": []  # Want to learn
            },
            "statistics": {
                "total_hours_logged": 0,
                "total_modules_completed": 0,
                "total_skills_completed": 0,
                "average_completion_rate": 0,
                "longest_streak_days": 0,
                "current_streak_days": 0
            },
            "achievements": [],
            "notes": []
        }
    
    def _save_profile(self):
        """Save profile to file"""
        try:
            self.profile["updated_at"] = datetime.now().isoformat()
            with open(self.profile_file, 'w') as f:
                json.dump(self.profile, f, indent=2)
        except Exception as e:
            print(f"Error saving profile: {e}")
    
    # Personal Info Methods
    
    def set_display_name(self, name: str):
        """Set user's display name"""
        self.profile["personal_info"]["display_name"] = name
        self._save_profile()
    
    def get_display_name(self) -> str:
        """Get user's display name"""
        return self.profile["personal_info"].get("display_name", self.user_id)
    
    # Learning Preferences Methods
    
    def set_learning_style(self, style: str):
        """Set preferred learning style"""
        valid_styles = ["visual", "auditory", "kinesthetic", "reading", "mixed"]
        if style.lower() in valid_styles:
            self.profile["learning_preferences"]["learning_style"] = style.lower()
            self._save_profile()
            log_agent_action("UserProfile", f"Learning style set: {style}")
    
    def get_learning_style(self) -> str:
        """Get preferred learning style"""
        return self.profile["learning_preferences"].get("learning_style", "mixed")
    
    def set_time_commitment(self, hours_per_week: int):
        """Set preferred time commitment"""
        self.profile["learning_preferences"]["preferred_time_commitment"] = hours_per_week
        self._save_profile()
    
    def get_time_commitment(self) -> int:
        """Get preferred time commitment"""
        return self.profile["learning_preferences"].get("preferred_time_commitment", 10)
    
    def set_study_schedule(self, days: List[str], session_length: int = 2):
        """Set preferred study schedule"""
        self.profile["learning_preferences"]["preferred_days"] = days
        self.profile["learning_preferences"]["preferred_session_length"] = session_length
        self._save_profile()
    
    def get_study_schedule(self) -> Dict:
        """Get preferred study schedule"""
        return {
            "days": self.profile["learning_preferences"].get("preferred_days", []),
            "session_length": self.profile["learning_preferences"].get("preferred_session_length", 2)
        }
    
    # Content Preferences Methods
    
    def add_favorite_platform(self, platform: str):
        """Add a favorite learning platform"""
        favorites = self.profile["content_preferences"]["favorite_platforms"]
        if platform not in favorites:
            favorites.append(platform)
            self._save_profile()
    
    def set_preferred_content_types(self, types: List[str]):
        """Set preferred content types"""
        self.profile["content_preferences"]["preferred_content_types"] = types
        self._save_profile()
    
    def get_content_preferences(self) -> Dict:
        """Get all content preferences"""
        return self.profile["content_preferences"]
    
    # Goals and Skills Methods
    
    def add_current_goal(self, skill: str, target_date: str = None):
        """Add a current learning goal"""
        goal = {
            "skill": skill,
            "started_at": datetime.now().isoformat(),
            "target_date": target_date,
            "status": "active"
        }
        self.profile["goals"]["current_goals"].append(goal)
        
        # Add to learning skills if not there
        if skill not in self.profile["skills"]["learning"]:
            self.profile["skills"]["learning"].append(skill)
        
        self._save_profile()
        log_agent_action("UserProfile", f"New goal added: {skill}")
    
    def complete_goal(self, skill: str):
        """Mark a goal as completed"""
        # Move from current to completed
        current = self.profile["goals"]["current_goals"]
        for i, goal in enumerate(current):
            if goal["skill"] == skill:
                goal["completed_at"] = datetime.now().isoformat()
                goal["status"] = "completed"
                self.profile["goals"]["completed_goals"].append(goal)
                current.pop(i)
                break
        
        # Update skills
        if skill in self.profile["skills"]["learning"]:
            self.profile["skills"]["learning"].remove(skill)
        if skill not in self.profile["skills"]["completed"]:
            self.profile["skills"]["completed"].append(skill)
        
        # Update statistics
        self.profile["statistics"]["total_skills_completed"] += 1
        
        self._save_profile()
        log_agent_action("UserProfile", f"Goal completed: {skill}")
    
    def get_current_goals(self) -> List[Dict]:
        """Get all current learning goals"""
        return self.profile["goals"]["current_goals"]
    
    def get_completed_skills(self) -> List[str]:
        """Get list of completed skills"""
        return self.profile["skills"]["completed"]
    
    # Statistics Methods
    
    def update_statistics(self, hours_logged: float = 0, modules_completed: int = 0):
        """Update learning statistics"""
        stats = self.profile["statistics"]
        stats["total_hours_logged"] += hours_logged
        stats["total_modules_completed"] += modules_completed
        self._save_profile()
    
    def get_statistics(self) -> Dict:
        """Get all statistics"""
        return self.profile["statistics"]
    
    # Achievements Methods
    
    def add_achievement(self, title: str, description: str):
        """Add an achievement"""
        achievement = {
            "title": title,
            "description": description,
            "earned_at": datetime.now().isoformat()
        }
        self.profile["achievements"].append(achievement)
        self._save_profile()
        log_agent_action("UserProfile", f"Achievement earned: {title}")
    
    def get_achievements(self) -> List[Dict]:
        """Get all achievements"""
        return self.profile["achievements"]
    
    # Personalization Methods
    
    def get_personalized_settings(self) -> Dict:
        """Get settings for personalizing learning paths"""
        return {
            "learning_style": self.get_learning_style(),
            "time_commitment": self.get_time_commitment(),
            "study_schedule": self.get_study_schedule(),
            "content_preferences": self.get_content_preferences(),
            "completed_skills": self.get_completed_skills(),
            "current_goals": [g["skill"] for g in self.get_current_goals()]
        }
    
    def get_profile_summary(self) -> str:
        """Get a formatted profile summary"""
        stats = self.get_statistics()
        
        summary = f"\n👤 USER PROFILE: {self.get_display_name()}\n"
        summary += "=" * 60 + "\n\n"
        
        summary += "📚 Learning Stats:\n"
        summary += f"  • Total Hours: {stats['total_hours_logged']}\n"
        summary += f"  • Modules Completed: {stats['total_modules_completed']}\n"
        summary += f"  • Skills Mastered: {stats['total_skills_completed']}\n"
        summary += f"  • Current Streak: {stats['current_streak_days']} days\n\n"
        
        summary += "🎯 Current Goals:\n"
        current_goals = self.get_current_goals()
        if current_goals:
            for goal in current_goals:
                summary += f"  • {goal['skill']}\n"
        else:
            summary += "  • No active goals\n"
        
        summary += f"\n✅ Completed Skills: {len(self.get_completed_skills())}\n"
        for skill in self.get_completed_skills():
            summary += f"  • {skill}\n"
        
        summary += f"\n⚙️ Preferences:\n"
        summary += f"  • Learning Style: {self.get_learning_style()}\n"
        summary += f"  • Time Commitment: {self.get_time_commitment()} hrs/week\n"
        
        return summary


# Test the user profile
if __name__ == "__main__":
    print("=" * 60)
    print("USER PROFILE - TEST")
    print("=" * 60)
    
    # Create profile
    profile = UserProfile(user_id="test_user")
    
    # Set personal info
    print("\n1️⃣ Setting up profile...")
    profile.set_display_name("Test Learner")
    profile.set_learning_style("hands-on")
    profile.set_time_commitment(12)
    profile.set_study_schedule(["Monday", "Wednesday", "Friday"], 2)
    print("   ✅ Profile configured")
    
    # Add goals
    print("\n2️⃣ Adding learning goals...")
    profile.add_current_goal("Python Programming")
    profile.add_current_goal("Data Science", "2025-03-01")
    print("   ✅ Goals added")
    
    # Add preferences
    print("\n3️⃣ Setting content preferences...")
    profile.add_favorite_platform("Coursera")
    profile.add_favorite_platform("FreeCodeCamp")
    profile.set_preferred_content_types(["video", "interactive", "projects"])
    print("   ✅ Preferences set")
    
    # Update statistics
    print("\n4️⃣ Updating statistics...")
    profile.update_statistics(hours_logged=15, modules_completed=3)
    print("   ✅ Statistics updated")
    
    # Add achievement
    print("\n5️⃣ Adding achievement...")
    profile.add_achievement("First Module", "Completed your first learning module!")
    print("   ✅ Achievement added")
    
    # Get personalized settings
    print("\n6️⃣ Getting personalized settings...")
    settings = profile.get_personalized_settings()
    print(f"   Learning Style: {settings['learning_style']}")
    print(f"   Time Commitment: {settings['time_commitment']} hrs/week")
    
    # Display full profile
    print("\n7️⃣ Profile Summary:")
    print(profile.get_profile_summary())
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)