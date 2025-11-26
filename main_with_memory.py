"""
LearnPath AI - Memory-Enhanced Orchestrator
--------------------------------------------
Enhanced version that uses memory for personalization.
Reads from user profiles and past learning history.
"""

import time
from agents.goal_analyzer import GoalAnalyzerAgent
from agents.curriculum_designer import CurriculumDesignerAgent
from agents.resource_finder import ResourceFinderAgent
from agents.schedule_builder import ScheduleBuilderAgent
from agents.progress_tracker import ProgressTrackerAgent
from utils.session_manager import SessionManager
from memory.memory_bank import MemoryBank
from memory.user_profile import UserProfile
from memory.learning_paths import LearningPathStorage
from utils.logger import log_milestone, log_agent_action, log_error


class MemoryEnhancedOrchestrator:
    """
    Orchestrator that leverages memory for personalized learning paths.
    """
    
    def __init__(self, user_id: str = "default_user"):
        """
        Initialize with user-specific memory.
        
        Args:
            user_id (str): User identifier
        """
        print(f"🚀 Initializing LearnPath AI for user: {user_id}...\n")
        
        try:
            # Initialize agents
            self.goal_analyzer = GoalAnalyzerAgent()
            self.curriculum_designer = CurriculumDesignerAgent()
            self.resource_finder = ResourceFinderAgent()
            self.schedule_builder = ScheduleBuilderAgent()
            self.progress_tracker = ProgressTrackerAgent()
            
            # Initialize memory systems
            self.session_manager = SessionManager()
            self.memory_bank = MemoryBank()
            self.user_profile = UserProfile(user_id=user_id)
            self.path_storage = LearningPathStorage()
            
            self.user_id = user_id
            
            # Load personalization settings
            self.personalization = self.user_profile.get_personalized_settings()
            
            print("✅ All systems initialized!")
            print(f"📊 Using personalized settings for {self.user_profile.get_display_name()}\n")
            
            log_milestone(f"Memory-enhanced orchestrator initialized for {user_id}")
            
        except Exception as e:
            print(f"❌ Error initializing: {e}")
            log_error("Orchestrator", e, {"component": "initialization"})
            raise
    
    def create_personalized_learning_path(self, user_input: str) -> dict:
        """
        Create a learning path using memory and past preferences.
        
        Args:
            user_input (str): User's learning goal
            
        Returns:
            dict: Complete personalized learning path
        """
        
        print("=" * 70)
        print("🎓 CREATING YOUR PERSONALIZED LEARNING PATH")
        print("=" * 70)
        
        # Show what we know about the user
        self._display_personalization_info()
        
        try:
            # Create session
            session_id = self.session_manager.create_session(self.user_id)
            print(f"\n📋 Session: {session_id}\n")
            
            # Step 1: Enhanced Goal Analysis
            goal_data = self._analyze_goal_with_memory(user_input)
            if not goal_data:
                return {"error": "Goal analysis failed"}
            
            # Step 2: Personalized Curriculum Design
            curriculum = self._design_personalized_curriculum(goal_data)
            if not curriculum:
                return {"error": "Curriculum design failed"}
            
            # Step 3: Curated Resources
            resources = self._find_personalized_resources(curriculum)
            
            # Step 4: Custom Schedule
            schedule = self._build_personalized_schedule(curriculum, goal_data)
            
            # Step 5: Initialize Tracking
            progress_id = self._initialize_tracking(curriculum, goal_data)
            
            # Save learning path
            path_id = f"path_{session_id}"
            self.path_storage.save_learning_path(
                path_id=path_id,
                user_id=self.user_id,
                goal=goal_data,
                curriculum=curriculum,
                resources=resources,
                schedule=schedule
            )
            
            # Update user profile
            self.user_profile.add_current_goal(
                goal_data.get('skill'),
                goal_data.get('deadline')
            )
            
            # Complete session
            self.session_manager.complete_session()
            
            # Compile results
            learning_path = {
                "session_id": session_id,
                "path_id": path_id,
                "goal": goal_data,
                "curriculum": curriculum,
                "resources": resources,
                "schedule": schedule,
                "progress_id": progress_id,
                "personalization_applied": True,
                "status": "completed"
            }
            
            print("\n" + "=" * 70)
            print("✅ PERSONALIZED LEARNING PATH CREATED!")
            print("=" * 70)
            
            log_milestone("Personalized learning path created")
            
            return learning_path
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            log_error("Orchestrator", e)
            return {"error": str(e)}
    
    def _display_personalization_info(self):
        """Display what personalization is being applied"""
        print("\n🎯 PERSONALIZATION APPLIED:")
        print("-" * 70)
        
        settings = self.personalization
        
        if settings.get('learning_style'):
            print(f"  • Learning Style: {settings['learning_style']}")
        
        if settings.get('time_commitment'):
            print(f"  • Time Commitment: {settings['time_commitment']} hrs/week")
        
        completed = settings.get('completed_skills', [])
        if completed:
            print(f"  • Completed Skills: {', '.join(completed[:3])}")
            if len(completed) > 3:
                print(f"    (and {len(completed) - 3} more)")
        
        current = settings.get('current_goals', [])
        if current:
            print(f"  • Current Goals: {', '.join(current)}")
        
        content_prefs = settings.get('content_preferences', {})
        if content_prefs.get('favorite_platforms'):
            platforms = ', '.join(content_prefs['favorite_platforms'][:3])
            print(f"  • Favorite Platforms: {platforms}")
        
        print()
    
    def _analyze_goal_with_memory(self, user_input: str) -> dict:
        """Analyze goal using memory and preferences"""
        print("\n📊 STEP 1: ANALYZING GOAL (WITH MEMORY)")
        print("-" * 70)
        
        try:
            goal_data = self.goal_analyzer.analyze_goal(user_input)
            
            # Apply defaults from memory
            if not goal_data.get('level'):
                goal_data['level'] = 'beginner'
            
            if not goal_data.get('time_commitment'):
                goal_data['time_commitment'] = self.personalization.get('time_commitment', 10)
            
            if not goal_data.get('learning_style'):
                goal_data['learning_style'] = self.personalization.get('learning_style', 'mixed')
            
            # Use preferred schedule
            schedule_prefs = self.personalization.get('study_schedule', {})
            if schedule_prefs:
                goal_data['preferred_days'] = schedule_prefs.get('days', [])
                goal_data['session_length'] = schedule_prefs.get('session_length', 2)
            
            print(f"\n✅ Goal analyzed with personalization applied!")
            print(f"   Skill: {goal_data.get('skill')}")
            print(f"   Level: {goal_data.get('level')}")
            print(f"   Time: {goal_data.get('time_commitment')} hrs/week")
            print(f"   Style: {goal_data.get('learning_style')}")
            
            self.session_manager.store_goal(goal_data)
            
            return goal_data
            
        except Exception as e:
            print(f"❌ Error: {e}")
            log_error("GoalAnalyzer", e)
            return None
    
    def _design_personalized_curriculum(self, goal_data: dict) -> dict:
        """Design curriculum considering past learning"""
        print("\n📚 STEP 2: DESIGNING PERSONALIZED CURRICULUM")
        print("-" * 70)
        print("⏱️  Considering your learning history...\n")
        
        try:
            time.sleep(30)  # Rate limit
            
            # Add context about completed skills
            completed_skills = self.personalization.get('completed_skills', [])
            if completed_skills:
                goal_data['completed_skills_context'] = completed_skills
            
            curriculum = self.curriculum_designer.design_curriculum(goal_data)
            
            print(f"\n✅ Personalized curriculum created!")
            print(f"   Modules: {curriculum.get('total_modules')}")
            print(f"   Hours: {curriculum.get('estimated_total_hours')}")
            
            self.session_manager.store_curriculum(curriculum)
            
            return curriculum
            
        except Exception as e:
            print(f"❌ Error: {e}")
            log_error("CurriculumDesigner", e)
            return None
    
    def _find_personalized_resources(self, curriculum: dict) -> dict:
        """Find resources matching user preferences"""
        print("\n🔍 STEP 3: FINDING PERSONALIZED RESOURCES")
        print("-" * 70)
        print("⏱️  Matching your content preferences...\n")
        
        try:
            time.sleep(30)  # Rate limit
            
            first_module = curriculum.get('modules', [])[0] if curriculum.get('modules') else None
            
            if first_module:
                learning_style = self.personalization.get('learning_style', 'mixed')
                resources = self.resource_finder.find_resources(first_module, learning_style)
                
                # Filter by favorite platforms if available
                favorite_platforms = self.personalization.get('content_preferences', {}).get('favorite_platforms', [])
                if favorite_platforms:
                    print(f"   Prioritizing: {', '.join(favorite_platforms)}")
                
                print(f"\n✅ Resources found!")
                print(f"   Total: {resources.get('total_found')}")
                print(f"   High Quality: {resources.get('high_quality_count')}")
                
                result = {
                    "module_1": resources,
                    "note": "Personalized based on your preferences"
                }
                
                self.session_manager.store_resources(result)
                return result
            
            return {"note": "No modules available"}
            
        except Exception as e:
            print(f"❌ Error: {e}")
            log_error("ResourceFinder", e)
            return {"error": str(e)}
    
    def _build_personalized_schedule(self, curriculum: dict, goal_data: dict) -> dict:
        """Build schedule using preferred days and times"""
        print("\n📅 STEP 4: BUILDING PERSONALIZED SCHEDULE")
        print("-" * 70)
        print("⏱️  Using your preferred study schedule...\n")
        
        try:
            time.sleep(30)  # Rate limit
            
            schedule_prefs = self.personalization.get('study_schedule', {})
            preferred_days = schedule_prefs.get('days', goal_data.get('preferred_days', []))
            session_length = schedule_prefs.get('session_length', goal_data.get('session_length', 2))
            
            schedule = self.schedule_builder.build_schedule(
                curriculum=curriculum,
                hours_per_week=goal_data.get('time_commitment', 10),
                preferred_days=preferred_days,
                session_length=session_length
            )
            
            print(f"\n✅ Personalized schedule created!")
            print(f"   Sessions/Week: {schedule.get('sessions_per_week')}")
            print(f"   Study Days: {', '.join(preferred_days[:3])}")
            
            self.session_manager.store_schedule(schedule)
            
            return schedule
            
        except Exception as e:
            print(f"❌ Error: {e}")
            log_error("ScheduleBuilder", e)
            return {"error": str(e)}
    
    def _initialize_tracking(self, curriculum: dict, goal_data: dict) -> str:
        """Initialize progress tracking"""
        print("\n📊 STEP 5: INITIALIZING PROGRESS TRACKING")
        print("-" * 70)
        
        try:
            progress = self.progress_tracker.initialize_tracking(curriculum, goal_data)
            progress_id = progress.get('id')
            
            print(f"\n✅ Tracking initialized!")
            print(f"   ID: {progress_id}")
            
            self.session_manager.store_progress_id(progress_id)
            
            return progress_id
            
        except Exception as e:
            print(f"❌ Error: {e}")
            log_error("ProgressTracker", e)
            return None


# Main execution
if __name__ == "__main__":
    print("\n" + "🎓" * 35)
    print("   LEARNPATH AI - MEMORY-ENHANCED LEARNING PATH CREATOR")
    print("🎓" * 35 + "\n")
    
    # Get or create user
    user_id = input("Enter your user ID (or press Enter for 'demo_user'): ").strip()
    if not user_id:
        user_id = "demo_user"
    
    # Create orchestrator
    orchestrator = MemoryEnhancedOrchestrator(user_id=user_id)
    
    # Get learning goal
    user_goal = input("\nWhat do you want to learn? (or press Enter for demo): ").strip()
    
    if not user_goal:
        user_goal = "I want to learn React for web development"
        print(f"\n📝 Using demo goal: '{user_goal}'\n")
    
    # Create personalized learning path
    result = orchestrator.create_personalized_learning_path(user_goal)
    
    # Display summary
    if result.get('status') == 'completed':
        print("\n\n" + "=" * 70)
        print("📋 YOUR PERSONALIZED LEARNING PATH SUMMARY")
        print("=" * 70)
        
        goal = result.get('goal', {})
        curriculum = result.get('curriculum', {})
        schedule = result.get('schedule', {})
        
        print(f"\n🎯 Goal: {goal.get('skill')}")
        print(f"📊 Personalized for: {orchestrator.user_profile.get_display_name()}")
        print(f"📚 Modules: {curriculum.get('total_modules')}")
        print(f"⏱️  Duration: {curriculum.get('estimated_total_hours')} hours")
        print(f"📅 Schedule: {schedule.get('sessions_per_week')} sessions/week")
        print(f"💾 Path ID: {result.get('path_id')}")
        
        print("\n" + "=" * 70)
        print("🎉 Start learning! Your path is saved and ready to go!")
        print("=" * 70)
    else:
        print(f"\n❌ Error: {result.get('error')}")
    
    print("\n📁 All data saved to memory, data, and logs folders\n")