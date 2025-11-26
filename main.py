"""
LearnPath AI - Main Orchestrator
---------------------------------
Coordinates all agents to create personalized learning paths.
This is the main entry point for the multi-agent system.
"""

import time
from agents.goal_analyzer import GoalAnalyzerAgent
from agents.curriculum_designer import CurriculumDesignerAgent
from agents.resource_finder import ResourceFinderAgent
from agents.schedule_builder import ScheduleBuilderAgent
from agents.progress_tracker import ProgressTrackerAgent
from utils.session_manager import SessionManager
from memory.memory_bank import MemoryBank
from utils.logger import log_milestone, log_agent_action, log_error


class LearnPathOrchestrator:
    """
    Main orchestrator that coordinates all agents to create
    a complete personalized learning path.
    """
    
    def __init__(self):
        """Initialize the orchestrator and all agents"""
        print("🚀 Initializing LearnPath AI...\n")
        
        try:
            # Initialize agents
            self.goal_analyzer = GoalAnalyzerAgent()
            self.curriculum_designer = CurriculumDesignerAgent()
            self.resource_finder = ResourceFinderAgent()
            self.schedule_builder = ScheduleBuilderAgent()
            self.progress_tracker = ProgressTrackerAgent()
            
            # Initialize session and memory
            self.session_manager = SessionManager()
            self.memory_bank = MemoryBank()
            
            print("✅ All agents initialized successfully!\n")
            log_milestone("LearnPath AI initialized")
            
        except Exception as e:
            print(f"❌ Error initializing: {e}")
            log_error("Orchestrator", e, {"component": "initialization"})
            raise
    
    def create_learning_path(self, user_input: str, user_id: str = "default_user") -> dict:
        """
        Create a complete learning path from user input.
        
        Args:
            user_input (str): User's learning goal description
            user_id (str): User identifier
            
        Returns:
            dict: Complete learning path with all components
        """
        
        print("=" * 70)
        print("🎓 CREATING YOUR PERSONALIZED LEARNING PATH")
        print("=" * 70)
        
        try:
            # Create new session
            session_id = self.session_manager.create_session(user_id)
            print(f"\n📋 Session ID: {session_id}\n")
            
            # Step 1: Goal Analysis
            goal_data = self._analyze_goal(user_input)
            if not goal_data:
                return {"error": "Goal analysis failed"}
            
            # Step 2: Curriculum Design
            curriculum = self._design_curriculum(goal_data)
            if not curriculum:
                return {"error": "Curriculum design failed"}
            
            # Step 3: Find Resources (for first module only to save time)
            resources = self._find_resources(curriculum)
            
            # Step 4: Build Schedule
            schedule = self._build_schedule(curriculum, goal_data)
            
            # Step 5: Initialize Progress Tracking
            progress_id = self._initialize_tracking(curriculum, goal_data)
            
            # Complete session
            self.session_manager.complete_session()
            
            # Update memory
            self._update_memory(goal_data, curriculum)
            
            # Compile results
            learning_path = {
                "session_id": session_id,
                "goal": goal_data,
                "curriculum": curriculum,
                "resources": resources,
                "schedule": schedule,
                "progress_id": progress_id,
                "status": "completed"
            }
            
            print("\n" + "=" * 70)
            print("✅ LEARNING PATH CREATED SUCCESSFULLY!")
            print("=" * 70)
            log_milestone("Learning path creation completed")
            
            return learning_path
            
        except Exception as e:
            print(f"\n❌ Error creating learning path: {e}")
            log_error("Orchestrator", e, {"step": "create_learning_path"})
            return {"error": str(e)}
    
    def _analyze_goal(self, user_input: str) -> dict:
        """Step 1: Analyze user's learning goal"""
        print("\n📊 STEP 1: ANALYZING YOUR LEARNING GOAL")
        print("-" * 70)
        
        try:
            log_agent_action("Orchestrator", "Starting goal analysis")
            
            # Analyze the goal
            goal_data = self.goal_analyzer.analyze_goal(user_input)
            
            # Set defaults if missing
            if not goal_data.get('level'):
                goal_data['level'] = 'beginner'
            
            # Ensure required fields have values
            if not goal_data.get('time_commitment'):
                goal_data['time_commitment'] = self.memory_bank.get_preference(
                    'preferred_time_commitment', 10
                ) or 10  # Ensure not None
            
            if not goal_data.get('learning_style'):
                goal_data['learning_style'] = self.memory_bank.get_preference(
                    'learning_style', 'mixed'
                ) or 'mixed'
            
            if not goal_data.get('deadline'):
                goal_data['deadline'] = 'flexible'
            
            if not goal_data.get('target_outcome'):
                goal_data['target_outcome'] = 'general proficiency'
            
            # Check if clarification needed
            if goal_data.get('needs_clarification'):
                print("\n💬 Goal needs clarification. Using defaults...")
                print(f"   Time: {goal_data['time_commitment']} hrs/week")
                print(f"   Style: {goal_data['learning_style']}")
            
            print(f"\n✅ Goal Analysis Complete!")
            print(f"   Skill: {goal_data.get('skill')}")
            print(f"   Level: {goal_data.get('level')}")
            print(f"   Time Commitment: {goal_data.get('time_commitment', 10)} hrs/week")
            
            self.session_manager.store_goal(goal_data)
            
            return goal_data
            
        except Exception as e:
            print(f"❌ Goal analysis error: {e}")
            log_error("GoalAnalyzer", e)
            return None
    
    def _design_curriculum(self, goal_data: dict) -> dict:
        """Step 2: Design curriculum"""
        print("\n📚 STEP 2: DESIGNING YOUR CURRICULUM")
        print("-" * 70)
        print("⏱️  This may take 30-60 seconds...\n")
        
        try:
            # Wait to avoid rate limits
            time.sleep(30)
            
            log_agent_action("Orchestrator", "Starting curriculum design")
            
            curriculum = self.curriculum_designer.design_curriculum(goal_data)
            
            print(f"\n✅ Curriculum Designed!")
            print(f"   Total Modules: {curriculum.get('total_modules')}")
            print(f"   Estimated Hours: {curriculum.get('estimated_total_hours')}")
            print(f"   Estimated Weeks: {curriculum.get('time_estimate', {}).get('estimated_weeks', 'N/A')}")
            
            # Show module titles
            print(f"\n   📖 Modules:")
            for module in curriculum.get('modules', [])[:5]:  # Show first 5
                print(f"      {module.get('module_number')}. {module.get('title')}")
            if len(curriculum.get('modules', [])) > 5:
                print(f"      ... and {len(curriculum.get('modules')) - 5} more")
            
            self.session_manager.store_curriculum(curriculum)
            
            return curriculum
            
        except Exception as e:
            print(f"❌ Curriculum design error: {e}")
            log_error("CurriculumDesigner", e)
            return None
    
    def _find_resources(self, curriculum: dict) -> dict:
        """Step 3: Find learning resources"""
        print("\n🔍 STEP 3: FINDING LEARNING RESOURCES")
        print("-" * 70)
        print("⏱️  Finding resources for Module 1...\n")
        
        try:
            # Wait to avoid rate limits
            time.sleep(30)
            
            log_agent_action("Orchestrator", "Starting resource finding")
            
            # For demo, just find resources for first module
            first_module = curriculum.get('modules', [])[0] if curriculum.get('modules') else None
            
            if first_module:
                learning_style = curriculum.get('goal_data', {}).get('learning_style', 'mixed')
                resources = self.resource_finder.find_resources(first_module, learning_style)
                
                print(f"\n✅ Resources Found!")
                print(f"   Total Resources: {resources.get('total_found')}")
                print(f"   High Quality (7+): {resources.get('high_quality_count')}")
                
                # Show top 3 resources
                print(f"\n   🏆 Top 3 Resources:")
                for i, res in enumerate(resources.get('resources', [])[:3], 1):
                    print(f"      {i}. {res.get('title')} ({res.get('quality_score')}/10)")
                
                result = {
                    "module_1": resources,
                    "note": "Resources found for Module 1 only (demo mode)"
                }
                
                self.session_manager.store_resources(result)
                return result
            else:
                return {"error": "No modules found"}
                
        except Exception as e:
            print(f"❌ Resource finding error: {e}")
            log_error("ResourceFinder", e)
            return {"error": str(e), "note": "Resource finding skipped"}
    
    def _build_schedule(self, curriculum: dict, goal_data: dict) -> dict:
        """Step 4: Build study schedule"""
        print("\n📅 STEP 4: BUILDING YOUR STUDY SCHEDULE")
        print("-" * 70)
        print("⏱️  Creating personalized schedule...\n")
        
        try:
            # Wait to avoid rate limits
            time.sleep(30)
            
            log_agent_action("Orchestrator", "Starting schedule building")
            
            hours_per_week = goal_data.get('time_commitment', 10)
            
            schedule = self.schedule_builder.build_schedule(
                curriculum=curriculum,
                hours_per_week=hours_per_week,
                session_length=2
            )
            
            print(f"\n✅ Schedule Created!")
            print(f"   Weekly Hours: {schedule.get('weekly_hours')}")
            print(f"   Sessions/Week: {schedule.get('sessions_per_week')}")
            
            # Show schedule days
            schedule_days = schedule.get('schedule', [])
            if schedule_days:
                print(f"\n   📆 Study Days:")
                for day in schedule_days[:5]:  # Show first 5 days
                    if day.get('sessions'):
                        print(f"      {day.get('day')}: {len(day.get('sessions'))} session(s)")
            
            self.session_manager.store_schedule(schedule)
            
            return schedule
            
        except Exception as e:
            print(f"❌ Schedule building error: {e}")
            log_error("ScheduleBuilder", e)
            return {"error": str(e)}
    
    def _initialize_tracking(self, curriculum: dict, goal_data: dict) -> str:
        """Step 5: Initialize progress tracking"""
        print("\n📊 STEP 5: INITIALIZING PROGRESS TRACKING")
        print("-" * 70)
        
        try:
            log_agent_action("Orchestrator", "Initializing progress tracking")
            
            progress = self.progress_tracker.initialize_tracking(curriculum, goal_data)
            progress_id = progress.get('id')
            
            print(f"\n✅ Progress Tracking Initialized!")
            print(f"   Tracking ID: {progress_id}")
            print(f"   Skill: {progress.get('skill')}")
            print(f"   Modules to Track: {progress.get('curriculum', {}).get('total_modules')}")
            
            self.session_manager.store_progress_id(progress_id)
            
            return progress_id
            
        except Exception as e:
            print(f"❌ Progress tracking error: {e}")
            log_error("ProgressTracker", e)
            return None
    
    def _update_memory(self, goal_data: dict, curriculum: dict):
        """Update memory bank with new learning path"""
        try:
            # Store preferences
            if goal_data.get('learning_style'):
                self.memory_bank.store_preference('learning_style', goal_data['learning_style'])
            
            if goal_data.get('time_commitment'):
                self.memory_bank.store_preference('preferred_time_commitment', goal_data['time_commitment'])
            
            # Add to learning history
            self.memory_bank.add_learning_history({
                "skill": goal_data.get('skill'),
                "level": goal_data.get('level'),
                "total_hours": curriculum.get('estimated_total_hours', 0),
                "completed": False
            })
            
            log_agent_action("Orchestrator", "Memory updated")
            
        except Exception as e:
            log_error("MemoryBank", e)


# Main execution
if __name__ == "__main__":
    print("\n" + "🎓" * 35)
    print("        LEARNPATH AI - PERSONALIZED LEARNING PATH CREATOR")
    print("🎓" * 35 + "\n")
    
    # Create orchestrator
    orchestrator = LearnPathOrchestrator()
    
    # Example usage
    user_goal = input("What do you want to learn? (or press Enter for demo): ").strip()
    
    if not user_goal:
        user_goal = "I want to learn Python programming for data science"
        print(f"\n📝 Using demo goal: '{user_goal}'\n")
    
    # Create learning path
    result = orchestrator.create_learning_path(user_goal)
    
    # Display summary if successful
    if result.get('status') == 'completed':
        print("\n\n" + "=" * 70)
        print("📋 YOUR LEARNING PATH SUMMARY")
        print("=" * 70)
        
        goal = result.get('goal', {})
        curriculum = result.get('curriculum', {})
        schedule = result.get('schedule', {})
        
        print(f"\n🎯 Goal: {goal.get('skill')}")
        print(f"📊 Level: {goal.get('level')}")
        print(f"⏰ Time Commitment: {goal.get('time_commitment', 10)} hours/week")
        print(f"\n📚 Curriculum: {curriculum.get('total_modules')} modules")
        print(f"⏱️  Estimated Duration: {curriculum.get('estimated_total_hours')} hours")
        print(f"📅 Study Schedule: {schedule.get('sessions_per_week')} sessions/week")
        print(f"📊 Progress Tracking: {result.get('progress_id')}")
        
        print("\n" + "=" * 70)
        print("🎉 You're all set! Start learning and track your progress!")
        print("=" * 70)
    else:
        print(f"\n❌ Error: {result.get('error')}")
    
    print("\n📁 Check logs/ folder for detailed execution logs")
    print("💾 Session saved for future reference\n")