"""
Learning Time Calculator Tool
------------------------------
Calculates estimated time needed to learn a skill based on difficulty,
current level, and available study time.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import log_tool_usage
from tools.difficulty_estimator import get_difficulty_score


# Base hours needed for each difficulty level (for beginners)
BASE_HOURS = {
    1: 40,   # Easy: 40 hours
    2: 100,  # Medium: 100 hours
    3: 200,  # Hard: 200 hours
    4: 350   # Very Hard: 350 hours
}

# Multipliers based on current skill level
LEVEL_MULTIPLIERS = {
    "beginner": 1.0,      # Full time needed
    "intermediate": 0.6,  # 40% faster with some background
    "advanced": 0.4       # 60% faster with strong background
}


def calculate_learning_time(
    skill: str,
    current_level: str = "beginner",
    hours_per_week: int = 5,
    difficulty_override: int = None
) -> dict:
    """
    Calculate estimated time to learn a skill.
    
    Args:
        skill (str): The skill to learn
        current_level (str): Current skill level (beginner/intermediate/advanced)
        hours_per_week (int): Hours available per week for study
        difficulty_override (int): Optional manual difficulty score (1-4)
        
    Returns:
        dict: Dictionary containing time estimates in various formats
    """
    
    # Get difficulty score
    if difficulty_override:
        difficulty_score = difficulty_override
    else:
        difficulty_score = get_difficulty_score(skill, current_level)
    
    # Calculate base hours needed
    base_hours = BASE_HOURS.get(difficulty_score, 100)
    
    # Apply level multiplier
    level_multiplier = LEVEL_MULTIPLIERS.get(current_level.lower(), 1.0)
    total_hours = base_hours * level_multiplier
    
    # Calculate time in different formats
    weeks = total_hours / hours_per_week
    months = weeks / 4.33  # Average weeks per month
    days_of_study = total_hours / (hours_per_week / 7)  # If studying every day
    
    # Calculate milestones (25%, 50%, 75%, 100%)
    milestones = {
        "25%": {
            "hours": total_hours * 0.25,
            "weeks": weeks * 0.25
        },
        "50%": {
            "hours": total_hours * 0.5,
            "weeks": weeks * 0.5
        },
        "75%": {
            "hours": total_hours * 0.75,
            "weeks": weeks * 0.75
        },
        "100%": {
            "hours": total_hours,
            "weeks": weeks
        }
    }
    
    # Determine pace description
    if hours_per_week >= 20:
        pace = "Intensive (full-time)"
    elif hours_per_week >= 10:
        pace = "Aggressive (part-time)"
    elif hours_per_week >= 5:
        pace = "Steady (sustainable)"
    else:
        pace = "Casual (slow but steady)"
    
    result = {
        "skill": skill,
        "difficulty_score": difficulty_score,
        "current_level": current_level,
        "hours_per_week": hours_per_week,
        "total_hours_needed": round(total_hours, 1),
        "estimated_weeks": round(weeks, 1),
        "estimated_months": round(months, 1),
        "estimated_days": round(days_of_study, 0),
        "pace": pace,
        "milestones": milestones,
        "completion_breakdown": {
            "daily_hours": round(hours_per_week / 7, 1),
            "weekly_hours": hours_per_week,
            "monthly_hours": round(hours_per_week * 4.33, 1)
        }
    }
    
    # Log the tool usage
    log_tool_usage(
        tool_name="time_calculator",
        inputs={
            "skill": skill,
            "current_level": current_level,
            "hours_per_week": hours_per_week
        },
        outputs=result
    )
    
    return result


def compare_time_commitments(skill: str, current_level: str, hours_options: list) -> dict:
    """
    Compare how long learning would take with different time commitments.
    
    Args:
        skill (str): The skill to learn
        current_level (str): Current skill level
        hours_options (list): List of hours per week to compare (e.g., [5, 10, 20])
        
    Returns:
        dict: Comparison of different time commitment scenarios
    """
    
    comparisons = []
    
    for hours in hours_options:
        result = calculate_learning_time(skill, current_level, hours)
        comparisons.append({
            "hours_per_week": hours,
            "weeks": result["estimated_weeks"],
            "months": result["estimated_months"],
            "pace": result["pace"]
        })
    
    return {
        "skill": skill,
        "comparisons": comparisons
    }


def calculate_deadline_feasibility(
    skill: str,
    current_level: str,
    deadline_weeks: int,
    hours_per_week: int
) -> dict:
    """
    Check if learning a skill is feasible within a given deadline.
    
    Args:
        skill (str): The skill to learn
        current_level (str): Current skill level
        deadline_weeks (int): Target deadline in weeks
        hours_per_week (int): Hours available per week
        
    Returns:
        dict: Feasibility analysis
    """
    
    # Get the standard estimate
    standard = calculate_learning_time(skill, current_level, hours_per_week)
    
    estimated_weeks = standard["estimated_weeks"]
    is_feasible = estimated_weeks <= deadline_weeks
    
    # Calculate what's needed to meet deadline
    if not is_feasible:
        required_hours_per_week = (standard["total_hours_needed"] / deadline_weeks)
    else:
        required_hours_per_week = hours_per_week
    
    result = {
        "skill": skill,
        "deadline_weeks": deadline_weeks,
        "estimated_weeks_needed": estimated_weeks,
        "current_hours_per_week": hours_per_week,
        "is_feasible": is_feasible,
        "weeks_difference": deadline_weeks - estimated_weeks,
        "required_hours_per_week": round(required_hours_per_week, 1),
        "recommendation": (
            "Your deadline is achievable with your current pace!" if is_feasible
            else f"To meet your deadline, increase study time to {round(required_hours_per_week, 1)} hours/week"
        )
    }
    
    return result


# Test the tool
if __name__ == "__main__":
    print("=" * 60)
    print("LEARNING TIME CALCULATOR - TESTS")
    print("=" * 60)
    
    # Test 1: Basic calculation
    print("\n--- Test 1: Basic Time Calculation ---")
    result = calculate_learning_time("Python programming", "beginner", 10)
    print(f"Skill: {result['skill']}")
    print(f"Total Hours: {result['total_hours_needed']}")
    print(f"Weeks: {result['estimated_weeks']}")
    print(f"Months: {result['estimated_months']}")
    print(f"Pace: {result['pace']}")
    
    # Test 2: Different experience levels
    print("\n--- Test 2: Level Impact ---")
    for level in ["beginner", "intermediate", "advanced"]:
        result = calculate_learning_time("React", level, 10)
        print(f"{level.capitalize()}: {result['estimated_weeks']} weeks ({result['total_hours_needed']} hours)")
    
    # Test 3: Compare time commitments
    print("\n--- Test 3: Different Time Commitments ---")
    comparison = compare_time_commitments("Machine Learning", "beginner", [5, 10, 20])
    print(f"Learning {comparison['skill']}:")
    for comp in comparison['comparisons']:
        print(f"  {comp['hours_per_week']} hrs/week: {comp['months']} months ({comp['pace']})")
    
    # Test 4: Deadline feasibility
    print("\n--- Test 4: Deadline Feasibility ---")
    feasibility = calculate_deadline_feasibility("Data Science", "beginner", 12, 10)
    print(f"Goal: Learn {feasibility['skill']} in {feasibility['deadline_weeks']} weeks")
    print(f"Feasible: {feasibility['is_feasible']}")
    print(f"Recommendation: {feasibility['recommendation']}")
    
    # Test 5: Milestones
    print("\n--- Test 5: Learning Milestones ---")
    result = calculate_learning_time("Web Development", "beginner", 8)
    print(f"Skill: {result['skill']}")
    print("Milestones:")
    for milestone, data in result['milestones'].items():
        print(f"  {milestone}: {data['hours']} hours ({data['weeks']:.1f} weeks)")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)