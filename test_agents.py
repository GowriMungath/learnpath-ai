"""
Test All Agents
---------------
Comprehensive test suite for all agents in the LearnPath AI system.
Tests each agent individually.
"""

from agents.goal_analyzer import GoalAnalyzerAgent
from agents.curriculum_designer import CurriculumDesignerAgent
from agents.resource_finder import ResourceFinderAgent
from agents.schedule_builder import ScheduleBuilderAgent
from agents.progress_tracker import ProgressTrackerAgent
from utils.logger import log_milestone
import time
import json


def test_goal_analyzer():
    """Test Goal Analyzer Agent"""
    print("\n" + "=" * 60)
    print("TEST 1: GOAL ANALYZER AGENT")
    print("=" * 60)
    
    log_milestone("Testing Goal Analyzer Agent")
    
    agent = GoalAnalyzerAgent()
    
    # Test analysis
    print("\n📝 Analyzing learning goal...")
    result = agent.analyze_goal("I want to learn React for web development as a beginner")
    
    print(f"\nSkill: {result.get('skill')}")
    print(f"Level: {result.get('level')}")
    print(f"Needs Clarification: {result.get('needs_clarification')}")
    
    # Accept None or empty level, set default
    if not result.get('level') or result.get('level') in [None, 'None', 'not specified', 'Not specified']:
        result['level'] = 'beginner'
        print(f"Set default level: beginner")
    
    if result.get('skill'):
        print("\n✅ Goal Analyzer: PASSED")
        return True, result
    else:
        print("\n❌ Goal Analyzer: FAILED")
        return False, None


def test_curriculum_designer(goal_data):
    """Test Curriculum Designer Agent"""
    print("\n" + "=" * 60)
    print("TEST 2: CURRICULUM DESIGNER AGENT")
    print("=" * 60)
    
    log_milestone("Testing Curriculum Designer Agent")
    
    # Wait for rate limit
    print("⏱️  Waiting 30 seconds for rate limit...")
    time.sleep(30)
    
    agent = CurriculumDesignerAgent()
    
    # Enhance goal data for testing
    test_goal = {
        **goal_data,
        "level": "beginner",
        "time_commitment": 10,
        "learning_style": "hands-on",
        "target_outcome": "Build projects"
    }
    
    print("\n📚 Designing curriculum...")
    curriculum = agent.design_curriculum(test_goal)
    
    print(f"\nTotal Modules: {curriculum.get('total_modules')}")
    print(f"Estimated Hours: {curriculum.get('estimated_total_hours')}")
    
    if curriculum.get('modules'):
        print(f"Modules Created: {len(curriculum.get('modules'))}")
        print("\n✅ Curriculum Designer: PASSED")
        return True, curriculum
    else:
        print("\n❌ Curriculum Designer: FAILED")
        return False, None


def test_resource_finder(curriculum):
    """Test Resource Finder Agent"""
    print("\n" + "=" * 60)
    print("TEST 3: RESOURCE FINDER AGENT")
    print("=" * 60)
    
    log_milestone("Testing Resource Finder Agent")
    
    # Wait for rate limit
    print("⏱️  Waiting 30 seconds for rate limit...")
    time.sleep(30)
    
    agent = ResourceFinderAgent()
    
    # Test with first module
    if curriculum.get('modules'):
        first_module = curriculum['modules'][0]
        print(f"\n🔍 Finding resources for: {first_module.get('title')}")
        
        resources = agent.find_resources(first_module, "hands-on")
        
        print(f"\nResources Found: {resources.get('total_found')}")
        print(f"High Quality (7+): {resources.get('high_quality_count')}")
        
        if resources.get('resources'):
            top_resource = resources['resources'][0]
            print(f"\nTop Resource: {top_resource.get('title')}")
            print(f"Quality Score: {top_resource.get('quality_score')}/10")
            print("\n✅ Resource Finder: PASSED")
            return True, resources
        
    print("\n❌ Resource Finder: FAILED")
    return False, None


def test_schedule_builder(curriculum):
    """Test Schedule Builder Agent"""
    print("\n" + "=" * 60)
    print("TEST 4: SCHEDULE BUILDER AGENT")
    print("=" * 60)
    
    log_milestone("Testing Schedule Builder Agent")
    
    # Wait for rate limit
    print("⏱️  Waiting 30 seconds for rate limit...")
    time.sleep(30)
    
    agent = ScheduleBuilderAgent()
    
    print("\n📅 Building weekly schedule...")
    schedule = agent.build_schedule(
        curriculum=curriculum,
        hours_per_week=10,
        session_length=2
    )
    
    print(f"\nWeekly Hours: {schedule.get('weekly_hours')}")
    print(f"Sessions per Week: {schedule.get('sessions_per_week')}")
    
    if schedule.get('schedule'):
        print(f"Days Scheduled: {len(schedule.get('schedule'))}")
        print("\n✅ Schedule Builder: PASSED")
        return True, schedule
    else:
        print("\n❌ Schedule Builder: FAILED")
        return False, None


def test_progress_tracker(curriculum):
    """Test Progress Tracker Agent"""
    print("\n" + "=" * 60)
    print("TEST 5: PROGRESS TRACKER AGENT")
    print("=" * 60)
    
    log_milestone("Testing Progress Tracker Agent")
    
    agent = ProgressTrackerAgent(progress_file="data/test_progress.json")
    
    test_goal = {
        "skill": curriculum.get('skill'),
        "level": "beginner",
        "time_commitment": 10
    }
    
    print("\n📊 Initializing progress tracking...")
    progress = agent.initialize_tracking(curriculum, test_goal)
    learning_id = progress['id']
    print(f"Learning ID: {learning_id}")
    
    print("\n📝 Logging test activity...")
    agent.log_activity(learning_id, 1, 2.5, notes="Test session")
    
    print("\n✅ Marking topic complete...")
    if curriculum.get('modules'):
        first_module = curriculum['modules'][0]
        if first_module.get('topics'):
            first_topic = first_module['topics'][0]['topic']
            agent.mark_topic_complete(learning_id, 1, first_topic)
    
    print("\n📈 Getting progress summary...")
    summary = agent.get_progress_summary(learning_id)
    print(f"\nOverall Progress: {summary.get('overall_progress')}%")
    print(f"Hours Logged: {summary.get('hours_logged')}")
    print(f"Status: {summary.get('status')}")
    
    if summary.get('overall_progress') is not None:
        print("\n✅ Progress Tracker: PASSED")
        return True, progress
    else:
        print("\n❌ Progress Tracker: FAILED")
        return False, None


def run_all_agent_tests():
    """Run all agent tests"""
    print("\n")
    print("🤖" * 30)
    print("AGENTS - COMPREHENSIVE TEST SUITE")
    print("🤖" * 30)
    print("\nNote: This will take ~3-4 minutes due to rate limits")
    
    results = []
    
    try:
        # Test 1: Goal Analyzer
        passed, goal_data = test_goal_analyzer()
        results.append(("Goal Analyzer", passed))
        
        if not passed or not goal_data:
            print("\n⚠️  Cannot continue without goal data")
            return
        
        # Test 2: Curriculum Designer
        passed, curriculum = test_curriculum_designer(goal_data)
        results.append(("Curriculum Designer", passed))
        
        if not passed or not curriculum:
            print("\n⚠️  Cannot continue without curriculum")
            return
        
        # Test 3: Resource Finder
        passed, resources = test_resource_finder(curriculum)
        results.append(("Resource Finder", passed))
        
        # Test 4: Schedule Builder
        passed, schedule = test_schedule_builder(curriculum)
        results.append(("Schedule Builder", passed))
        
        # Test 5: Progress Tracker (no API calls, no wait needed)
        passed, progress = test_progress_tracker(curriculum)
        results.append(("Progress Tracker", passed))
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        all_passed = all(result[1] for result in results)
        
        for agent_name, passed in results:
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"{agent_name}: {status}")
        
        print("=" * 60)
        
        if all_passed:
            print("\n🎉 ALL AGENT TESTS PASSED! 🎉")
            log_milestone("All agent tests completed successfully")
        else:
            print("\n⚠️  Some tests failed. Review output above.")
        
        print("\n📁 Check logs folder for detailed execution logs")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ TEST SUITE FAILED")
        print("=" * 60)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_agent_tests()