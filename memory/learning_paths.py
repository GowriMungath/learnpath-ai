"""
Learning Paths Storage
----------------------
Stores and retrieves complete learning paths.
Allows users to resume, review, or share their learning paths.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from utils.logger import log_agent_action


class LearningPathStorage:
    """
    Manages storage and retrieval of learning paths.
    """
    
    def __init__(self, storage_file: str = "data/learning_paths.json"):
        """
        Initialize learning path storage.
        
        Args:
            storage_file (str): File to store learning paths
        """
        self.storage_file = storage_file
        self._ensure_directory()
        self.paths = self._load_paths()
    
    def _ensure_directory(self):
        """Create directory if needed"""
        directory = os.path.dirname(self.storage_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def _load_paths(self) -> Dict:
        """Load all learning paths"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading paths: {e}")
                return {}
        return {}
    
    def _save_paths(self):
        """Save all paths to file"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.paths, f, indent=2)
        except Exception as e:
            print(f"Error saving paths: {e}")
    
    def save_learning_path(
        self,
        path_id: str,
        user_id: str,
        goal: Dict,
        curriculum: Dict,
        resources: Dict = None,
        schedule: Dict = None,
        metadata: Dict = None
    ) -> bool:
        """
        Save a complete learning path.
        
        Args:
            path_id (str): Unique path identifier
            user_id (str): User who created this path
            goal (dict): Goal data
            curriculum (dict): Curriculum data
            resources (dict): Resources data (optional)
            schedule (dict): Schedule data (optional)
            metadata (dict): Additional metadata (optional)
            
        Returns:
            bool: Success status
        """
        try:
            learning_path = {
                "path_id": path_id,
                "user_id": user_id,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "status": "active",
                "skill": goal.get("skill"),
                "level": goal.get("level"),
                "goal": goal,
                "curriculum": curriculum,
                "resources": resources,
                "schedule": schedule,
                "metadata": metadata or {},
                "version": 1
            }
            
            self.paths[path_id] = learning_path
            self._save_paths()
            
            log_agent_action("LearningPathStorage", f"Path saved: {path_id}")
            return True
            
        except Exception as e:
            print(f"Error saving learning path: {e}")
            return False
    
    def get_learning_path(self, path_id: str) -> Optional[Dict]:
        """
        Retrieve a learning path by ID.
        
        Args:
            path_id (str): Path identifier
            
        Returns:
            dict: Learning path data or None
        """
        return self.paths.get(path_id)
    
    def update_learning_path(self, path_id: str, updates: Dict) -> bool:
        """
        Update an existing learning path.
        
        Args:
            path_id (str): Path identifier
            updates (dict): Fields to update
            
        Returns:
            bool: Success status
        """
        if path_id not in self.paths:
            return False
        
        try:
            path = self.paths[path_id]
            path.update(updates)
            path["updated_at"] = datetime.now().isoformat()
            path["version"] = path.get("version", 1) + 1
            
            self._save_paths()
            log_agent_action("LearningPathStorage", f"Path updated: {path_id}")
            return True
            
        except Exception as e:
            print(f"Error updating path: {e}")
            return False
    
    def get_user_paths(self, user_id: str) -> List[Dict]:
        """
        Get all learning paths for a user.
        
        Args:
            user_id (str): User identifier
            
        Returns:
            list: List of learning paths
        """
        user_paths = []
        for path_id, path in self.paths.items():
            if path.get("user_id") == user_id:
                user_paths.append(path)
        
        # Sort by created date (newest first)
        user_paths.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return user_paths
    
    def get_paths_by_skill(self, skill: str) -> List[Dict]:
        """
        Get all paths for a specific skill.
        
        Args:
            skill (str): Skill name
            
        Returns:
            list: List of learning paths for that skill
        """
        matching_paths = []
        for path in self.paths.values():
            if path.get("skill", "").lower() == skill.lower():
                matching_paths.append(path)
        
        return matching_paths
    
    def mark_path_completed(self, path_id: str) -> bool:
        """
        Mark a learning path as completed.
        
        Args:
            path_id (str): Path identifier
            
        Returns:
            bool: Success status
        """
        if path_id in self.paths:
            self.paths[path_id]["status"] = "completed"
            self.paths[path_id]["completed_at"] = datetime.now().isoformat()
            self._save_paths()
            log_agent_action("LearningPathStorage", f"Path completed: {path_id}")
            return True
        return False
    
    def archive_path(self, path_id: str) -> bool:
        """
        Archive a learning path.
        
        Args:
            path_id (str): Path identifier
            
        Returns:
            bool: Success status
        """
        if path_id in self.paths:
            self.paths[path_id]["status"] = "archived"
            self.paths[path_id]["archived_at"] = datetime.now().isoformat()
            self._save_paths()
            return True
        return False
    
    def delete_path(self, path_id: str) -> bool:
        """
        Delete a learning path.
        
        Args:
            path_id (str): Path identifier
            
        Returns:
            bool: Success status
        """
        if path_id in self.paths:
            del self.paths[path_id]
            self._save_paths()
            log_agent_action("LearningPathStorage", f"Path deleted: {path_id}")
            return True
        return False
    
    def get_path_summary(self, path_id: str) -> Optional[Dict]:
        """
        Get a summary of a learning path.
        
        Args:
            path_id (str): Path identifier
            
        Returns:
            dict: Path summary or None
        """
        path = self.get_learning_path(path_id)
        if not path:
            return None
        
        curriculum = path.get("curriculum", {})
        
        return {
            "path_id": path_id,
            "skill": path.get("skill"),
            "level": path.get("level"),
            "status": path.get("status"),
            "created_at": path.get("created_at"),
            "total_modules": curriculum.get("total_modules", 0),
            "estimated_hours": curriculum.get("estimated_total_hours", 0),
            "has_resources": path.get("resources") is not None,
            "has_schedule": path.get("schedule") is not None
        }
    
    def list_all_paths(self, user_id: str = None, status: str = None) -> List[Dict]:
        """
        List all paths with optional filtering.
        
        Args:
            user_id (str): Filter by user (optional)
            status (str): Filter by status (optional)
            
        Returns:
            list: List of path summaries
        """
        summaries = []
        
        for path_id, path in self.paths.items():
            # Apply filters
            if user_id and path.get("user_id") != user_id:
                continue
            if status and path.get("status") != status:
                continue
            
            summary = self.get_path_summary(path_id)
            if summary:
                summaries.append(summary)
        
        # Sort by created date
        summaries.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return summaries
    
    def export_path(self, path_id: str, export_file: str) -> bool:
        """
        Export a learning path to a separate file.
        
        Args:
            path_id (str): Path identifier
            export_file (str): File to export to
            
        Returns:
            bool: Success status
        """
        path = self.get_learning_path(path_id)
        if not path:
            return False
        
        try:
            with open(export_file, 'w') as f:
                json.dump(path, f, indent=2)
            log_agent_action("LearningPathStorage", f"Path exported: {path_id}")
            return True
        except Exception as e:
            print(f"Error exporting path: {e}")
            return False
    
    def import_path(self, import_file: str, user_id: str) -> Optional[str]:
        """
        Import a learning path from file.
        
        Args:
            import_file (str): File to import from
            user_id (str): User importing the path
            
        Returns:
            str: New path ID or None
        """
        try:
            with open(import_file, 'r') as f:
                imported_path = json.load(f)
            
            # Generate new path ID
            new_path_id = f"imported_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Update user_id and timestamps
            imported_path["path_id"] = new_path_id
            imported_path["user_id"] = user_id
            imported_path["created_at"] = datetime.now().isoformat()
            imported_path["status"] = "active"
            
            self.paths[new_path_id] = imported_path
            self._save_paths()
            
            log_agent_action("LearningPathStorage", f"Path imported: {new_path_id}")
            return new_path_id
            
        except Exception as e:
            print(f"Error importing path: {e}")
            return None


# Test the learning path storage
if __name__ == "__main__":
    print("=" * 60)
    print("LEARNING PATH STORAGE - TEST")
    print("=" * 60)
    
    # Create storage
    storage = LearningPathStorage(storage_file="data/test_learning_paths.json")
    
    # Create test data
    test_goal = {
        "skill": "Python Programming",
        "level": "beginner",
        "time_commitment": 10
    }
    
    test_curriculum = {
        "skill": "Python Programming",
        "total_modules": 4,
        "estimated_total_hours": 100,
        "modules": []
    }
    
    # Save learning path
    print("\n1️⃣ Saving learning path...")
    path_id = "test_path_001"
    success = storage.save_learning_path(
        path_id=path_id,
        user_id="test_user",
        goal=test_goal,
        curriculum=test_curriculum
    )
    print(f"   ✅ Path saved: {success}")
    
    # Retrieve path
    print("\n2️⃣ Retrieving learning path...")
    retrieved = storage.get_learning_path(path_id)
    print(f"   Skill: {retrieved['skill']}")
    print(f"   Status: {retrieved['status']}")
    
    # Get path summary
    print("\n3️⃣ Getting path summary...")
    summary = storage.get_path_summary(path_id)
    print(f"   Modules: {summary['total_modules']}")
    print(f"   Hours: {summary['estimated_hours']}")
    
    # List user paths
    print("\n4️⃣ Listing user paths...")
    user_paths = storage.get_user_paths("test_user")
    print(f"   Total paths: {len(user_paths)}")
    
    # Mark completed
    print("\n5️⃣ Marking path as completed...")
    storage.mark_path_completed(path_id)
    print("   ✅ Path marked complete")
    
    # Export path
    print("\n6️⃣ Exporting path...")
    storage.export_path(path_id, "data/exported_path.json")
    print("   ✅ Path exported")
    
    # List all paths
    print("\n7️⃣ Listing all paths...")
    all_paths = storage.list_all_paths()
    for path in all_paths:
        print(f"   - {path['path_id']}: {path['skill']} ({path['status']})")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)