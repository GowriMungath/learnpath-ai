"""
LearnPath AI - Interactive CLI
-------------------------------
Complete command-line interface for creating and managing learning paths.
Includes all Phase 6 features: menu, validation, progress display, commands.
"""

import sys
import time
from datetime import datetime
from typing import Optional

# Import all components
from main_with_memory import MemoryEnhancedOrchestrator
from memory.user_profile import UserProfile
from memory.learning_paths import LearningPathStorage
from memory.progress_store import ProgressStore
from agents.progress_tracker import ProgressTrackerAgent
from utils.logger import log_milestone


class LearnPathCLI:
    """
    Interactive Command-Line Interface for LearnPath AI.
    """
    
    def __init__(self):
        """Initialize the CLI"""
        self.user_id = None
        self.orchestrator = None
        self.user_profile = None
        self.path_storage = None
        self.progress_store = None
        self.progress_tracker = None
        self.current_path_id = None
        self.running = True
    
    def start(self):
        """Start the CLI application"""
        self.display_welcome()
        self.user_login()
        
        while self.running:
            self.display_main_menu()
            choice = self.get_menu_choice()
            self.handle_menu_choice(choice)
        
        self.display_goodbye()
    
    # Display Methods
    
    def display_welcome(self):
        """Display welcome screen"""
        self.clear_screen()
        print("\n" + "🎓" * 35)
        print(" " * 20 + "LEARNPATH AI")
        print(" " * 12 + "Your Personalized Learning Path Creator")
        print("🎓" * 35 + "\n")
        time.sleep(1)
    
    def display_main_menu(self):
        """Display main menu"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print(f"👤 USER: {self.user_profile.get_display_name()}")
        print("=" * 70 + "\n")
        
        print("📋 MAIN MENU:")
        print("-" * 70)
        print("  1. 🆕 Create New Learning Path")
        print("  2. 📚 View My Learning Paths")
        print("  3. 📊 View Progress")
        print("  4. ✏️  Log Study Session")
        print("  5. ⚙️  Manage Profile")
        print("  6. 📈 View Statistics")
        print("  7. 🏆 View Achievements")
        print("  8. ❓ Help")
        print("  9. 🚪 Exit")
        print("-" * 70)
    
    def display_goodbye(self):
        """Display goodbye message"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("\n  🎉 Thank you for using LearnPath AI!")
        print("  💪 Keep learning and growing!\n")
        print("=" * 70 + "\n")
    
    def clear_screen(self):
        """Clear the terminal screen"""
        print("\n" * 50)  # Simple cross-platform clear
    
    # Input Validation Methods (Step 34)
    
    def get_menu_choice(self) -> str:
        """Get and validate menu choice"""
        while True:
            choice = input("\n👉 Enter your choice (1-9): ").strip()
            if choice in ['1', '2', '3', '4', '5', '6', '7', '8', '9']:
                return choice
            print("❌ Invalid choice. Please enter a number between 1 and 9.")
    
    def get_yes_no(self, prompt: str) -> bool:
        """Get yes/no input with validation"""
        while True:
            response = input(f"{prompt} (y/n): ").strip().lower()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            print("❌ Please enter 'y' for yes or 'n' for no.")
    
    def get_number(self, prompt: str, min_val: int = None, max_val: int = None) -> int:
        """Get number input with validation"""
        while True:
            try:
                value = int(input(f"{prompt}: ").strip())
                
                if min_val is not None and value < min_val:
                    print(f"❌ Value must be at least {min_val}.")
                    continue
                
                if max_val is not None and value > max_val:
                    print(f"❌ Value must be at most {max_val}.")
                    continue
                
                return value
            except ValueError:
                print("❌ Please enter a valid number.")
    
    def get_float(self, prompt: str, min_val: float = None, max_val: float = None) -> float:
        """Get float input with validation"""
        while True:
            try:
                value = float(input(f"{prompt}: ").strip())
                
                if min_val is not None and value < min_val:
                    print(f"❌ Value must be at least {min_val}.")
                    continue
                
                if max_val is not None and value > max_val:
                    print(f"❌ Value must be at most {max_val}.")
                    continue
                
                return value
            except ValueError:
                print("❌ Please enter a valid number.")
    
    def get_non_empty_input(self, prompt: str) -> str:
        """Get non-empty string input"""
        while True:
            value = input(f"{prompt}: ").strip()
            if value:
                return value
            print("❌ This field cannot be empty.")
    
    def get_choice_from_list(self, prompt: str, options: list) -> str:
        """Get choice from a list of options"""
        print(f"\n{prompt}")
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        
        while True:
            try:
                choice = int(input(f"\n👉 Enter choice (1-{len(options)}): ").strip())
                if 1 <= choice <= len(options):
                    return options[choice - 1]
                print(f"❌ Please enter a number between 1 and {len(options)}.")
            except ValueError:
                print("❌ Please enter a valid number.")
    
    # Command Handlers (Steps 33, 36)
    
    def user_login(self):
        """Handle user login/registration"""
        print("\n🔐 USER LOGIN")
        print("-" * 70)
        
        user_id = input("Enter your username (or press Enter for 'guest'): ").strip()
        if not user_id:
            user_id = "guest"
        
        self.user_id = user_id
        
        # Initialize components
        print("\n⏳ Loading your profile...")
        self.user_profile = UserProfile(user_id=user_id)
        self.path_storage = LearningPathStorage()
        self.progress_store = ProgressStore()
        self.progress_tracker = ProgressTrackerAgent()
        
        # Check if new user
        if not self.user_profile.get_display_name():
            print("\n👋 Welcome! Looks like you're new here.")
            display_name = input("What should we call you? ").strip()
            if display_name:
                self.user_profile.set_display_name(display_name)
        
        print(f"\n✅ Welcome back, {self.user_profile.get_display_name()}!")
        time.sleep(1)
    
    def handle_menu_choice(self, choice: str):
        """Handle main menu selection"""
        if choice == '1':
            self.create_new_learning_path()
        elif choice == '2':
            self.view_learning_paths()
        elif choice == '3':
            self.view_progress()
        elif choice == '4':
            self.log_study_session()
        elif choice == '5':
            self.manage_profile()
        elif choice == '6':
            self.view_statistics()
        elif choice == '7':
            self.view_achievements()
        elif choice == '8':
            self.show_help()
        elif choice == '9':
            self.running = False
    
    # Command: Create Learning Path
    
    def create_new_learning_path(self):
        """Create a new learning path (Command: create)"""
        self.clear_screen()
        print("\n🆕 CREATE NEW LEARNING PATH")
        print("=" * 70 + "\n")
        
        # Get learning goal
        print("What would you like to learn?")
        print("(Be specific! e.g., 'Python for data science', 'React for web development')\n")
        
        goal = self.get_non_empty_input("📝 Your learning goal")
        
        print("\n⏳ Creating your personalized learning path...")
        print("   This will take 3-4 minutes due to AI processing.\n")
        
        confirm = self.get_yes_no("Continue")
        
        if not confirm:
            print("\n❌ Creation cancelled.")
            input("\nPress Enter to continue...")
            return
        
        try:
            # Initialize orchestrator if needed
            if not self.orchestrator:
                self.orchestrator = MemoryEnhancedOrchestrator(user_id=self.user_id)
            
            # Create learning path
            result = self.orchestrator.create_personalized_learning_path(goal)
            
            if result.get('status') == 'completed':
                self.current_path_id = result.get('path_id')
                print("\n\n✅ Learning path created successfully!")
                print(f"📊 Path ID: {self.current_path_id}")
                
                # Display summary
                self._display_path_summary(result)
                
            else:
                print(f"\n❌ Error: {result.get('error')}")
            
        except Exception as e:
            print(f"\n❌ Error creating learning path: {e}")
        
        input("\n\nPress Enter to continue...")
    
    def _display_path_summary(self, result: dict):
        """Display learning path summary"""
        goal = result.get('goal', {})
        curriculum = result.get('curriculum', {})
        schedule = result.get('schedule', {})
        resources = result.get('resources', {})
        
        print("\n" + "=" * 70)
        print("📋 YOUR LEARNING PATH SUMMARY")
        print("=" * 70)
        
        print(f"\n🎯 Skill: {goal.get('skill')}")
        print(f"📊 Level: {goal.get('level')}")
        print(f"⏰ Time: {goal.get('time_commitment')} hours/week")
        print(f"\n📚 Curriculum: {curriculum.get('total_modules')} modules")
        print(f"⏱️  Duration: ~{curriculum.get('estimated_total_hours')} hours")
        print(f"📅 Schedule: {schedule.get('sessions_per_week')} sessions/week")
        
        print("\n📖 Modules:")
        for module in curriculum.get('modules', [])[:5]:
            print(f"   {module.get('module_number')}. {module.get('title')}")
        if len(curriculum.get('modules', [])) > 5:
            print(f"   ... and {len(curriculum.get('modules')) - 5} more")

        print("\n📚 Recommended Resources:")
        if not resources:
            print("   No resources found.")
        else:
            for key, module_data in resources.items():
                if key.startswith('module_') and 'resources' in module_data:
                    print(f"\n  Module: {module_data.get('module')}")
                    top_resource = module_data['resources'][0] if module_data['resources'] else None
                    if top_resource:
                        print(f"    • {top_resource.get('title')} ({top_resource.get('type')}) - {top_resource.get('source')}")
                    else:
                        print("    • No resources available for this module.")




    
    # Command: View Learning Paths
    
    def view_learning_paths(self):
        """View all learning paths (Command: view)"""
        self.clear_screen()
        print("\n📚 MY LEARNING PATHS")
        print("=" * 70 + "\n")
        
        # Get user's paths
        paths = self.path_storage.get_user_paths(self.user_id)
        
        if not paths:
            print("   No learning paths found.")
            print("\n   💡 Create your first learning path from the main menu!")
            input("\n\nPress Enter to continue...")
            return
        
        # Display paths
        print(f"Found {len(paths)} learning path(s):\n")
        
        for i, path in enumerate(paths, 1):
            status_emoji = "✅" if path.get('status') == 'completed' else "🔄"
            print(f"{status_emoji} {i}. {path.get('skill')} ({path.get('level')})")
            print(f"      Created: {path.get('created_at', 'N/A')[:10]}")
            print(f"      Status: {path.get('status', 'unknown')}")
            print(f"      Modules: {path.get('curriculum', {}).get('total_modules', 0)}")
            print()
        
        # Option to view details
        if self.get_yes_no("\nView details of a path?"):
            choice = self.get_number("Enter path number", 1, len(paths))
            self._display_path_details(paths[choice - 1])
        
        input("\n\nPress Enter to continue...")
    
    def _display_path_details(self, path: dict):
        """Display detailed path information"""
        self.clear_screen()
        print("\n📖 LEARNING PATH DETAILS")
        print("=" * 70 + "\n")
        
        print(f"🎯 Skill: {path.get('skill')}")
        print(f"📊 Level: {path.get('level')}")
        print(f"📅 Created: {path.get('created_at', 'N/A')[:10]}")
        print(f"✅ Status: {path.get('status')}")
        
        curriculum = path.get('curriculum', {})
        print(f"\n📚 Total Modules: {curriculum.get('total_modules')}")
        print(f"⏱️  Estimated Hours: {curriculum.get('estimated_total_hours')}")
        
        print("\n📖 Module List:")
        for module in curriculum.get('modules', []):
            print(f"   {module.get('module_number')}. {module.get('title')}")
            print(f"      Topics: {len(module.get('topics', []))}")
            print(f"      Hours: {module.get('estimated_hours')}")
            print()
    
    # Command: View Progress (Step 35)
    
    def view_progress(self):
        """View learning progress (Command: progress)"""
        self.clear_screen()
        print("\n📊 MY LEARNING PROGRESS")
        print("=" * 70 + "\n")
        
        # Get current goals
        current_goals = self.user_profile.get_current_goals()
        
        if not current_goals:
            print("   No active learning goals.")
            print("\n   💡 Create a learning path to start tracking progress!")
            input("\n\nPress Enter to continue...")
            return
        
        # Display each goal's progress
        for i, goal in enumerate(current_goals, 1):
            skill = goal.get('skill')
            print(f"\n{i}. {skill}")
            print("-" * 70)
            
            # Try to get progress data
            # This is simplified - in real app, you'd link path_id to progress_id
            stats = self.user_profile.get_statistics()
            print(f"   Total Hours Logged: {stats.get('total_hours_logged', 0)}")
            print(f"   Modules Completed: {stats.get('total_modules_completed', 0)}")
        
        # Show overall stats
        print("\n\n📈 OVERALL STATISTICS")
        print("-" * 70)
        stats = self.user_profile.get_statistics()
        print(f"   Total Skills Learning: {len(current_goals)}")
        print(f"   Skills Completed: {stats.get('total_skills_completed', 0)}")
        print(f"   Total Study Hours: {stats.get('total_hours_logged', 0)}")
        print(f"   Current Streak: {stats.get('current_streak_days', 0)} days")
        
        input("\n\nPress Enter to continue...")
    
    # Command: Log Study Session (Step 36)
    
    def log_study_session(self):
        """Log a study session (Command: update)"""
        self.clear_screen()
        print("\n✏️  LOG STUDY SESSION")
        print("=" * 70 + "\n")
        
        # Get current goals
        goals = self.user_profile.get_current_goals()
        
        if not goals:
            print("   No active learning goals.")
            input("\n\nPress Enter to continue...")
            return
        
        # Select goal
        print("Which skill did you study?")
        skill_names = [g.get('skill') for g in goals]
        skill = self.get_choice_from_list("Select skill:", skill_names)
        
        # Get session details
        print(f"\n📚 Logging session for: {skill}")
        hours = self.get_float("\nHow many hours did you study?", 0.1, 24)
        
        notes = input("Session notes (optional): ").strip()
        
        # Update profile statistics
        self.user_profile.update_statistics(hours_logged=hours)
        
        print(f"\n✅ Session logged successfully!")
        print(f"   Hours: {hours}")
        print(f"   Total hours: {self.user_profile.get_statistics()['total_hours_logged']}")
        
        input("\n\nPress Enter to continue...")
    
    # Command: Manage Profile
    
    def manage_profile(self):
        """Manage user profile settings"""
        self.clear_screen()
        print("\n⚙️  PROFILE SETTINGS")
        print("=" * 70 + "\n")
        
        print("1. Update Display Name")
        print("2. Set Learning Style")
        print("3. Set Time Commitment")
        print("4. Set Study Schedule")
        print("5. View Profile Summary")
        print("6. Back to Main Menu")
        
        choice = input("\n👉 Enter choice (1-6): ").strip()
        
        if choice == '1':
            name = self.get_non_empty_input("\nNew display name")
            self.user_profile.set_display_name(name)
            print("✅ Display name updated!")
        
        elif choice == '2':
            styles = ["visual", "auditory", "kinesthetic", "reading", "mixed"]
            style = self.get_choice_from_list("\nSelect learning style:", styles)
            self.user_profile.set_learning_style(style)
            print(f"✅ Learning style set to: {style}")
        
        elif choice == '3':
            hours = self.get_number("\nHours per week you can commit", 1, 168)
            self.user_profile.set_time_commitment(hours)
            print(f"✅ Time commitment set to: {hours} hours/week")
        
        elif choice == '4':
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            print("\nSelect your preferred study days (enter numbers separated by spaces):")
            for i, day in enumerate(days, 1):
                print(f"  {i}. {day}")
            
            selected = input("\n👉 Enter day numbers (e.g., 1 3 5): ").strip().split()
            study_days = [days[int(n)-1] for n in selected if n.isdigit() and 1 <= int(n) <= 7]
            
            session_length = self.get_number("Preferred session length (hours)", 1, 8)
            
            self.user_profile.set_study_schedule(study_days, session_length)
            print(f"✅ Study schedule updated!")
        
        elif choice == '5':
            print(self.user_profile.get_profile_summary())
        
        input("\n\nPress Enter to continue...")
    
    # Command: View Statistics
    
    def view_statistics(self):
        """View detailed statistics"""
        self.clear_screen()
        print("\n📈 DETAILED STATISTICS")
        print("=" * 70 + "\n")
        
        stats = self.user_profile.get_statistics()
        
        print("📊 Learning Stats:")
        print(f"   Total Hours: {stats['total_hours_logged']}")
        print(f"   Modules Completed: {stats['total_modules_completed']}")
        print(f"   Skills Completed: {stats['total_skills_completed']}")
        print(f"   Current Streak: {stats['current_streak_days']} days")
        print(f"   Longest Streak: {stats['longest_streak_days']} days")
        
        print("\n📚 Current Goals:")
        for goal in self.user_profile.get_current_goals():
            print(f"   • {goal.get('skill')}")
        
        print("\n✅ Completed Skills:")
        completed = self.user_profile.get_completed_skills()
        if completed:
            for skill in completed:
                print(f"   • {skill}")
        else:
            print("   None yet - keep learning!")
        
        input("\n\nPress Enter to continue...")
    
    # Command: View Achievements
    
    def view_achievements(self):
        """View earned achievements"""
        self.clear_screen()
        print("\n🏆 ACHIEVEMENTS")
        print("=" * 70 + "\n")
        
        achievements = self.user_profile.get_achievements()
        
        if not achievements:
            print("   No achievements yet.")
            print("\n   💡 Keep learning to unlock achievements!")
        else:
            for i, achievement in enumerate(achievements, 1):
                print(f"{i}. 🏆 {achievement.get('title')}")
                print(f"      {achievement.get('description')}")
                print(f"      Earned: {achievement.get('earned_at', 'N/A')[:10]}")
                print()
        
        input("\n\nPress Enter to continue...")
    
    # Command: Help
    
    def show_help(self):
        """Show help information"""
        self.clear_screen()
        print("\n❓ HELP & GUIDE")
        print("=" * 70 + "\n")
        
        print("📖 How to use LearnPath AI:\n")
        
        print("1️⃣  CREATE - Generate a personalized learning path")
        print("    • Enter what you want to learn")
        print("    • AI creates curriculum, finds resources, builds schedule")
        print("    • Takes 3-4 minutes to process\n")
        
        print("2️⃣  VIEW - See all your learning paths")
        print("    • Review paths you've created")
        print("    • Check modules and topics\n")
        
        print("3️⃣  PROGRESS - Track your learning progress")
        print("    • See completed modules")
        print("    • View study statistics\n")
        
        print("4️⃣  LOG - Record study sessions")
        print("    • Log hours spent studying")
        print("    • Build your study streak\n")
        
        print("5️⃣  PROFILE - Customize your settings")
        print("    • Set learning preferences")
        print("    • Update study schedule\n")
        
        print("💡 Tips:")
        print("   • Be specific when creating learning paths")
        print("   • Log sessions regularly to track progress")
        print("   • Review your paths to stay motivated")
        
        input("\n\nPress Enter to continue...")


# Main entry point
def main():
    """Main entry point for the CLI"""
    try:
        cli = LearnPathCLI()
        cli.start()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()