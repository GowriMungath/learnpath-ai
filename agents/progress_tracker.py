"""
Progress Tracker Agent
-----------------------
Tracks learning progress, logs completion, and provides insights.
Monitors which modules/topics are completed and suggests adjustments.
"""

from datetime import datetime
import json
import os
from utils.logger import log_agent_action, log_milestone
from utils.observability import trace_agent_call


class ProgressTrackerAgent:
    """
    Agent that tracks and analyzes learning progress.
    Stores progress data and provides insights.
    """
    
    def __init__(self, progress_file: str = "data/progress.json"):
        """
        Initialize the Progress Tracker Agent.
        
        Args:
            progress_file (str): Path to store progress data
        """
        self.progress_file = progress_file
        self._ensure_data_directory()
        self.progress_data = self._load_progress()
    
    def _ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        data_dir = os.path.dirname(self.progress_file)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def _load_progress(self) -> dict:
        """Load progress data from file"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading progress: {e}")
                return {}
        return {}
    
    def _save_progress(self):
        """Save progress data to file"""
        try:
            with open(self.progress_file, 'w') as f:
                json.dump(self.progress_data, f, indent=2)
        except Exception as e:
            print(f"Error saving progress: {e}")

    @trace_agent_call("ProgressTracker", "initialize_tracking")
    def initialize_tracking(self, curriculum: dict, goal_data: dict) -> dict:
        """
        Initialize progress tracking for a new curriculum.
        
        Args:
            curriculum (dict): The curriculum to track
            goal_data (dict): Learning goal information
            
        Returns:
            dict: Initialized progress structure
        """
        
        log_agent_action("ProgressTracker", "Initializing tracking", 
                        {"skill": curriculum.get("skill")})
        
        learning_id = f"learning_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        progress = {
            "id": learning_id,
            "skill": curriculum.get("skill"),
            "start_date": datetime.now().strftime('%Y-%m-%d'),
            "goal_data": goal_data,
            "curriculum": {
                "total_modules": curriculum.get("total_modules"),
                "estimated_hours": curriculum.get("estimated_total_hours")
            },
            "modules": {},
            "statistics": {
                "total_hours_logged": 0,
                "modules_completed": 0,
                "topics_completed": 0,
                "last_activity": None
            }
        }
        
        # Initialize each module
        for module in curriculum.get('modules', []):
            module_id = f"module_{module.get('module_number')}"
            progress['modules'][module_id] = {
                "module_number": module.get('module_number'),
                "title": module.get('title'),
                "status": "not_started",  # not_started, in_progress, completed
                "start_date": None,
                "completion_date": None,
                "hours_spent": 0,
                "topics": {}
            }
            
            # Initialize each topic
            for topic in module.get('topics', []):
                topic_key = topic.get('topic').lower().replace(' ', '_')
                progress['modules'][module_id]['topics'][topic_key] = {
                    "name": topic.get('topic'),
                    "status": "not_started",
                    "completion_date": None,
                    "notes": []
                }
        
        self.progress_data[learning_id] = progress
        self._save_progress()
        
        log_milestone(f"Progress tracking initialized for {curriculum.get('skill')}")
        
        return progress
    
    @trace_agent_call("ProgressTracker", "log_activity")
    def log_activity(
        self,
        learning_id: str,
        module_number: int,
        hours_spent: float,
        topic: str = None,
        notes: str = ""
    ) -> dict:
        """
        Log a learning activity.
        
        Args:
            learning_id (str): The learning path ID
            module_number (int): Module being worked on
            hours_spent (float): Hours spent in this session
            topic (str): Specific topic (optional)
            notes (str): Session notes
            
        Returns:
            dict: Updated progress
        """
        
        if learning_id not in self.progress_data:
            return {"error": "Learning ID not found"}
        
        log_agent_action("ProgressTracker", "Logging activity", 
                        {"module": module_number, "hours": hours_spent})
        
        progress = self.progress_data[learning_id]
        module_id = f"module_{module_number}"
        
        if module_id not in progress['modules']:
            return {"error": "Module not found"}
        
        module = progress['modules'][module_id]
        
        # Update module status
        if module['status'] == 'not_started':
            module['status'] = 'in_progress'
            module['start_date'] = datetime.now().strftime('%Y-%m-%d')
        
        # Add hours
        module['hours_spent'] += hours_spent
        progress['statistics']['total_hours_logged'] += hours_spent
        progress['statistics']['last_activity'] = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        # Log topic progress if specified
        if topic:
            topic_key = topic.lower().replace(' ', '_')
            if topic_key in module['topics']:
                if notes:
                    module['topics'][topic_key]['notes'].append({
                        "date": datetime.now().strftime('%Y-%m-%d'),
                        "note": notes
                    })
        
        self._save_progress()
        
        return progress
    
    @trace_agent_call("ProgressTracker", "mark_topic_complete")
    def mark_topic_complete(self, learning_id: str, module_number: int, topic: str) -> dict:
        """
        Mark a topic as completed.
        
        Args:
            learning_id (str): The learning path ID
            module_number (int): Module number
            topic (str): Topic name
            
        Returns:
            dict: Updated progress
        """
        
        log_agent_action("ProgressTracker", "Marking topic complete", 
                        {"module": module_number, "topic": topic})
        
        progress = self.progress_data[learning_id]
        module_id = f"module_{module_number}"
        module = progress['modules'][module_id]
        
        topic_key = topic.lower().replace(' ', '_')
        if topic_key in module['topics']:
            module['topics'][topic_key]['status'] = 'completed'
            module['topics'][topic_key]['completion_date'] = datetime.now().strftime('%Y-%m-%d')
            progress['statistics']['topics_completed'] += 1
        
        self._save_progress()
        
        return progress
    
    @trace_agent_call("ProgressTracker", "mark_module_complete")
    def mark_module_complete(self, learning_id: str, module_number: int) -> dict:
        """
        Mark an entire module as completed.
        
        Args:
            learning_id (str): The learning path ID
            module_number (int): Module number
            
        Returns:
            dict: Updated progress
        """
        
        log_agent_action("ProgressTracker", "Marking module complete", 
                        {"module": module_number})
        
        progress = self.progress_data[learning_id]
        module_id = f"module_{module_number}"
        module = progress['modules'][module_id]
        
        module['status'] = 'completed'
        module['completion_date'] = datetime.now().strftime('%Y-%m-%d')
        progress['statistics']['modules_completed'] += 1
        
        # Mark all topics complete
        for topic_key in module['topics']:
            if module['topics'][topic_key]['status'] != 'completed':
                module['topics'][topic_key]['status'] = 'completed'
                module['topics'][topic_key]['completion_date'] = datetime.now().strftime('%Y-%m-%d')
        
        self._save_progress()
        log_milestone(f"Module {module_number} completed!")
        
        return progress
    
    @trace_agent_call("ProgressTracker", "get_progress_summary")
    def get_progress_summary(self, learning_id: str) -> dict:
        """
        Get a summary of progress.
        
        Args:
            learning_id (str): The learning path ID
            
        Returns:
            dict: Progress summary with percentages and insights
        """
        
        if learning_id not in self.progress_data:
            return {"error": "Learning ID not found"}
        
        progress = self.progress_data[learning_id]
        stats = progress['statistics']
        total_modules = progress['curriculum']['total_modules']
        
        # Calculate percentages
        module_completion_pct = (stats['modules_completed'] / total_modules * 100) if total_modules > 0 else 0
        
        # Calculate total topics
        total_topics = sum(len(m['topics']) for m in progress['modules'].values())
        topic_completion_pct = (stats['topics_completed'] / total_topics * 100) if total_topics > 0 else 0
        
        # Calculate overall progress
        overall_pct = (module_completion_pct + topic_completion_pct) / 2
        
        summary = {
            "skill": progress['skill'],
            "start_date": progress['start_date'],
            "overall_progress": round(overall_pct, 1),
            "modules_completed": f"{stats['modules_completed']}/{total_modules}",
            "topics_completed": f"{stats['topics_completed']}/{total_topics}",
            "hours_logged": stats['total_hours_logged'],
            "last_activity": stats['last_activity'],
            "status": self._get_status(overall_pct)
        }
        
        return summary
    
    def _get_status(self, progress_pct: float) -> str:
        """Get status description based on progress"""
        if progress_pct >= 100:
            return "Completed! 🎉"
        elif progress_pct >= 75:
            return "Almost there! 🚀"
        elif progress_pct >= 50:
            return "Great progress! 💪"
        elif progress_pct >= 25:
            return "Making headway 📚"
        else:
            return "Just getting started 🌱"
    
    def format_progress(self, learning_id: str) -> str:
        """
        Format progress for display.
        
        Args:
            learning_id (str): The learning path ID
            
        Returns:
            str: Formatted progress report
        """
        
        summary = self.get_progress_summary(learning_id)
        progress = self.progress_data[learning_id]
        
        output = f"\n📊 PROGRESS REPORT: {summary['skill']}\n"
        output += "=" * 60 + "\n"
        output += f"Started: {summary['start_date']}\n"
        output += f"Overall Progress: {summary['overall_progress']}% - {summary['status']}\n"
        output += f"Modules: {summary['modules_completed']}\n"
        output += f"Topics: {summary['topics_completed']}\n"
        output += f"Hours Logged: {summary['hours_logged']}\n"
        output += f"Last Activity: {summary['last_activity']}\n\n"
        
        output += "MODULE BREAKDOWN:\n"
        output += "-" * 60 + "\n"
        
        for module_id, module in progress['modules'].items():
            status_emoji = "✅" if module['status'] == 'completed' else "🔄" if module['status'] == 'in_progress' else "⭕"
            output += f"\n{status_emoji} Module {module['module_number']}: {module['title']}\n"
            output += f"   Status: {module['status'].replace('_', ' ').title()}\n"
            output += f"   Hours: {module['hours_spent']}\n"
            
            completed_topics = sum(1 for t in module['topics'].values() if t['status'] == 'completed')
            total_topics = len(module['topics'])
            output += f"   Topics: {completed_topics}/{total_topics} completed\n"
        
        return output


# Test the agent
if __name__ == "__main__":
    print("=" * 60)
    print("PROGRESS TRACKER AGENT - TEST")
    print("=" * 60)
    
    # Create agent
    agent = ProgressTrackerAgent(progress_file="data/test_progress.json")
    
    # Test curriculum
    test_curriculum = {
        "skill": "Python Programming",
        "total_modules": 2,
        "estimated_total_hours": 50,
        "modules": [
            {
                "module_number": 1,
                "title": "Python Basics",
                "estimated_hours": 20,
                "topics": [
                    {"topic": "Variables", "estimated_hours": 5},
                    {"topic": "Control Flow", "estimated_hours": 5}
                ]
            },
            {
                "module_number": 2,
                "title": "Functions",
                "estimated_hours": 30,
                "topics": [
                    {"topic": "Function Basics", "estimated_hours": 10}
                ]
            }
        ]
    }
    
    test_goal = {
        "skill": "Python Programming",
        "level": "beginner",
        "time_commitment": 10
    }
    
    print("\n1️⃣ Initializing progress tracking...")
    progress = agent.initialize_tracking(test_curriculum, test_goal)
    learning_id = progress['id']
    print(f"   Created: {learning_id}")
    
    print("\n2️⃣ Logging some activities...")
    agent.log_activity(learning_id, 1, 3.0, "Variables", "Learned about data types")
    agent.log_activity(learning_id, 1, 2.5, "Control Flow", "Practiced if/else statements")
    print("   ✅ Logged 5.5 hours")
    
    print("\n3️⃣ Marking topics complete...")
    agent.mark_topic_complete(learning_id, 1, "Variables")
    print("   ✅ Variables completed")
    
    print("\n4️⃣ Getting progress summary...")
    summary = agent.get_progress_summary(learning_id)
    print(f"   Overall: {summary['overall_progress']}%")
    print(f"   Status: {summary['status']}")
    
    print("\n5️⃣ Full progress report:")
    report = agent.format_progress(learning_id)
    print(report)
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)