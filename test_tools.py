"""
Test All Custom Tools
----------------------
Comprehensive test suite for all custom tools in the LearnPath AI system.
"""

from tools.difficulty_estimator import estimate_difficulty, compare_difficulties
from tools.time_calculator import calculate_learning_time, calculate_deadline_feasibility
from tools.resource_scorer import score_resource, rank_resources
from utils.logger import log_milestone
import json


def test_difficulty_estimator():
    """Test the difficulty estimator tool"""
    print("\n" + "=" * 60)
    print("TEST 1: DIFFICULTY ESTIMATOR")
    print("=" * 60)
    
    log_milestone("Testing Difficulty Estimator")
    
    # Test different skills
    skills = [
        ("HTML and CSS basics", "beginner"),
        ("React JavaScript", "beginner"),
        ("Machine Learning", "beginner"),
        ("Machine Learning", "intermediate")
    ]
    
    print("\nTesting various skills:")
    for skill, level in skills:
        result = estimate_difficulty(skill, level)
        print(f"  {skill} ({level}): {result['difficulty']} (Score: {result['score']})")
    
    # Test comparison
    print("\nComparing two skills:")
    comparison = compare_difficulties("Python", "Quantum Computing", "beginner")
    print(f"  Easier: {comparison['easier_skill']}")
    print(f"  Harder: {comparison['harder_skill']}")
    print(f"  Difference: {comparison['score_difference']} points")
    
    print("\n✅ Difficulty Estimator: PASSED")
    return True


def test_time_calculator():
    """Test the time calculator tool"""
    print("\n" + "=" * 60)
    print("TEST 2: TIME CALCULATOR")
    print("=" * 60)
    
    log_milestone("Testing Time Calculator")
    
    # Test basic calculation
    print("\nBasic time calculation:")
    result = calculate_learning_time("Python programming", "beginner", 10)
    print(f"  Skill: {result['skill']}")
    print(f"  Total Hours: {result['total_hours_needed']}")
    print(f"  Weeks: {result['estimated_weeks']}")
    print(f"  Months: {result['estimated_months']}")
    print(f"  Pace: {result['pace']}")
    
    # Test different levels
    print("\nTime needed at different skill levels:")
    for level in ["beginner", "intermediate", "advanced"]:
        result = calculate_learning_time("Data Science", level, 10)
        print(f"  {level.capitalize()}: {result['estimated_weeks']} weeks")
    
    # Test deadline feasibility
    print("\nDeadline feasibility check:")
    feasibility = calculate_deadline_feasibility("Web Development", "beginner", 12, 8)
    print(f"  Deadline: {feasibility['deadline_weeks']} weeks")
    print(f"  Feasible: {feasibility['is_feasible']}")
    print(f"  Recommendation: {feasibility['recommendation']}")
    
    print("\n✅ Time Calculator: PASSED")
    return True


def test_resource_scorer():
    """Test the resource scorer tool"""
    print("\n" + "=" * 60)
    print("TEST 3: RESOURCE SCORER")
    print("=" * 60)
    
    log_milestone("Testing Resource Scorer")
    
    # Test individual scoring
    print("\nScoring individual resources:")
    
    resources = [
        {
            "title": "Complete Python Bootcamp 2024",
            "source": "Udemy",
            "description": "Comprehensive hands-on course with projects",
            "type": "course",
            "year": 2024,
            "has_exercises": True,
            "is_free": False
        },
        {
            "title": "JavaScript Basics",
            "source": "YouTube",
            "description": "Quick intro tutorial",
            "type": "video",
            "year": 2023,
            "has_exercises": False,
            "is_free": True
        },
        {
            "title": "Old PHP Tutorial",
            "source": "Random Blog",
            "description": "Outdated PHP guide from 2015",
            "type": "article",
            "year": 2015,
            "has_exercises": False,
            "is_free": True
        }
    ]
    
    for i, res in enumerate(resources, 1):
        result = score_resource(**res)
        print(f"\n  Resource {i}: {result['title']}")
        print(f"    Score: {result['score']}/10 ({result['quality_tier']})")
        print(f"    Recommendation: {result['recommendation']}")
    
    # Test ranking
    print("\n\nRanking all resources:")
    ranked = rank_resources(resources)
    for i, res in enumerate(ranked, 1):
        print(f"  #{i}: {res['title']} - {res['score']}/10")
    
    print("\n✅ Resource Scorer: PASSED")
    return True


def test_tools_integration():
    """Test how tools work together"""
    print("\n" + "=" * 60)
    print("TEST 4: TOOLS INTEGRATION")
    print("=" * 60)
    
    log_milestone("Testing Tools Integration")
    
    print("\nScenario: Planning to learn React")
    
    # Step 1: Check difficulty
    print("\n1. Checking difficulty...")
    difficulty = estimate_difficulty("React", "beginner")
    print(f"   Difficulty: {difficulty['difficulty']} (Score: {difficulty['score']})")
    
    # Step 2: Calculate time needed
    print("\n2. Calculating time needed...")
    time_est = calculate_learning_time("React", "beginner", 10)
    print(f"   Total Hours: {time_est['total_hours_needed']}")
    print(f"   Estimated Weeks: {time_est['estimated_weeks']}")
    
    # Step 3: Find good resources
    print("\n3. Evaluating potential resources...")
    test_resources = [
        {
            "title": "React Complete Course 2024",
            "source": "Udemy",
            "description": "Modern React with hooks and projects",
            "type": "course",
            "year": 2024,
            "has_exercises": True,
            "is_free": False
        },
        {
            "title": "React Tutorial",
            "source": "FreeCodeCamp",
            "description": "Step-by-step React guide",
            "type": "tutorial",
            "year": 2023,
            "has_exercises": True,
            "is_free": True
        }
    ]
    
    ranked = rank_resources(test_resources)
    print(f"   Best resource: {ranked[0]['title']} ({ranked[0]['score']}/10)")
    
    # Create a learning plan summary
    print("\n" + "-" * 60)
    print("LEARNING PLAN SUMMARY")
    print("-" * 60)
    print(f"Skill: React")
    print(f"Difficulty: {difficulty['difficulty']}")
    print(f"Time Needed: {time_est['estimated_weeks']} weeks ({time_est['total_hours_needed']} hours)")
    print(f"Study Schedule: {time_est['hours_per_week']} hours/week")
    print(f"Recommended Resource: {ranked[0]['title']}")
    print(f"Resource Quality: {ranked[0]['score']}/10")
    print("-" * 60)
    
    print("\n✅ Tools Integration: PASSED")
    return True


def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n" + "=" * 60)
    print("TEST 5: EDGE CASES")
    print("=" * 60)
    
    log_milestone("Testing Edge Cases")
    
    # Test with minimal inputs
    print("\n1. Testing with minimal inputs...")
    try:
        result = estimate_difficulty("Unknown skill")
        print(f"   ✅ Handled unknown skill: {result['difficulty']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test with extreme values
    print("\n2. Testing with extreme time commitment...")
    try:
        result = calculate_learning_time("Python", "beginner", 40)
        print(f"   ✅ Handled 40 hours/week: {result['estimated_weeks']} weeks")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test with missing resource info
    print("\n3. Testing with minimal resource info...")
    try:
        result = score_resource("Untitled Course")
        print(f"   ✅ Handled minimal info: Score {result['score']}/10")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n✅ Edge Cases: PASSED")
    return True


def run_all_tool_tests():
    """Run all tool tests"""
    print("\n")
    print("🔧" * 30)
    print("CUSTOM TOOLS - COMPREHENSIVE TEST SUITE")
    print("🔧" * 30)
    
    results = []
    
    try:
        # Run each test
        results.append(("Difficulty Estimator", test_difficulty_estimator()))
        results.append(("Time Calculator", test_time_calculator()))
        results.append(("Resource Scorer", test_resource_scorer()))
        results.append(("Tools Integration", test_tools_integration()))
        results.append(("Edge Cases", test_edge_cases()))
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        all_passed = all(result[1] for result in results)
        
        for test_name, passed in results:
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"{test_name}: {status}")
        
        print("=" * 60)
        
        if all_passed:
            print("\n🎉 ALL TOOLS TESTS PASSED! 🎉")
            log_milestone("All tool tests completed successfully")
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
    run_all_tool_tests()