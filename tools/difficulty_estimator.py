"""
Skill Difficulty Estimator Tool
--------------------------------
Estimates how difficult it is to learn a particular skill based on various factors.
This is a custom tool that agents can use to assess learning difficulty.
"""

from utils.logger import log_tool_usage


# Define difficulty levels and their characteristics
DIFFICULTY_LEVELS = {
    "EASY": {
        "score": 1,
        "description": "Can be learned with basic effort in a short time",
        "typical_hours": "20-50 hours"
    },
    "MEDIUM": {
        "score": 2,
        "description": "Requires consistent practice and moderate time investment",
        "typical_hours": "50-150 hours"
    },
    "HARD": {
        "score": 3,
        "description": "Demands significant time, practice, and prerequisite knowledge",
        "typical_hours": "150-300 hours"
    },
    "VERY_HARD": {
        "score": 4,
        "description": "Requires extensive study, prerequisites, and long-term commitment",
        "typical_hours": "300+ hours"
    }
}

# Keywords that indicate different difficulty levels
EASY_KEYWORDS = [
    "basics", "introduction", "beginner", "fundamentals", "getting started",
    "html", "css", "markdown", "spreadsheets", "basic excel"
]

MEDIUM_KEYWORDS = [
    "javascript", "python", "web development", "frontend", "backend",
    "sql", "git", "api", "react", "vue", "node", "data analysis"
]

HARD_KEYWORDS = [
    "machine learning", "ai", "deep learning", "data science",
    "cloud architecture", "devops", "system design", "blockchain",
    "advanced", "computer vision", "nlp", "kubernetes"
]

VERY_HARD_KEYWORDS = [
    "quantum computing", "advanced mathematics", "theoretical physics",
    "phd level", "research", "cryptography", "compiler design",
    "distributed systems", "high-frequency trading algorithms"
]


def estimate_difficulty(skill: str, current_level: str = "beginner") -> dict:
    """
    Estimate the difficulty of learning a skill.
    
    Args:
        skill (str): The skill or topic to evaluate
        current_level (str): Current skill level (beginner/intermediate/advanced)
        
    Returns:
        dict: Dictionary containing:
            - difficulty: The difficulty level (EASY/MEDIUM/HARD/VERY_HARD)
            - score: Numeric score (1-4)
            - description: Description of what this difficulty means
            - typical_hours: Estimated hours needed
            - reasoning: Why this difficulty was assigned
    """
    
    skill_lower = skill.lower()
    
    # Check keywords to determine base difficulty
    difficulty = "MEDIUM"  # Default
    reasoning_points = []
    
    # Check for very hard skills first
    if any(keyword in skill_lower for keyword in VERY_HARD_KEYWORDS):
        difficulty = "VERY_HARD"
        reasoning_points.append("Advanced/specialized topic requiring deep expertise")
    
    # Check for hard skills
    elif any(keyword in skill_lower for keyword in HARD_KEYWORDS):
        difficulty = "HARD"
        reasoning_points.append("Complex topic with multiple interconnected concepts")
    
    # Check for easy skills
    elif any(keyword in skill_lower for keyword in EASY_KEYWORDS):
        difficulty = "EASY"
        reasoning_points.append("Foundational topic with straightforward concepts")
    
    # Check for medium skills
    elif any(keyword in skill_lower for keyword in MEDIUM_KEYWORDS):
        difficulty = "MEDIUM"
        reasoning_points.append("Moderate complexity requiring consistent practice")
    
    # Adjust based on current level
    if current_level.lower() == "beginner":
        reasoning_points.append("Starting from beginner level")
    elif current_level.lower() == "intermediate":
        # Reduce difficulty slightly for intermediate learners
        if difficulty == "VERY_HARD":
            difficulty = "HARD"
        elif difficulty == "HARD":
            difficulty = "MEDIUM"
        reasoning_points.append("Building on intermediate knowledge")
    elif current_level.lower() == "advanced":
        # Reduce difficulty more for advanced learners
        if difficulty == "VERY_HARD":
            difficulty = "HARD"
        elif difficulty == "HARD":
            difficulty = "MEDIUM"
        elif difficulty == "MEDIUM":
            difficulty = "EASY"
        reasoning_points.append("Leveraging advanced existing knowledge")
    
    # Get difficulty details
    difficulty_info = DIFFICULTY_LEVELS[difficulty]
    
    # Build result
    result = {
        "skill": skill,
        "difficulty": difficulty,
        "score": difficulty_info["score"],
        "description": difficulty_info["description"],
        "typical_hours": difficulty_info["typical_hours"],
        "current_level": current_level,
        "reasoning": ". ".join(reasoning_points) if reasoning_points else "Based on general assessment"
    }
    
    # Log the tool usage
    log_tool_usage(
        tool_name="difficulty_estimator",
        inputs={"skill": skill, "current_level": current_level},
        outputs=result
    )
    
    return result


def get_difficulty_score(skill: str, current_level: str = "beginner") -> int:
    """
    Get just the numeric difficulty score (1-4).
    Convenience function for quick assessments.
    
    Args:
        skill (str): The skill to evaluate
        current_level (str): Current skill level
        
    Returns:
        int: Difficulty score (1=Easy, 2=Medium, 3=Hard, 4=Very Hard)
    """
    result = estimate_difficulty(skill, current_level)
    return result["score"]


def compare_difficulties(skill1: str, skill2: str, current_level: str = "beginner") -> dict:
    """
    Compare the difficulty of two skills.
    
    Args:
        skill1 (str): First skill
        skill2 (str): Second skill
        current_level (str): Current skill level
        
    Returns:
        dict: Comparison results including which is harder and by how much
    """
    
    diff1 = estimate_difficulty(skill1, current_level)
    diff2 = estimate_difficulty(skill2, current_level)
    
    score_diff = abs(diff1["score"] - diff2["score"])
    
    if diff1["score"] > diff2["score"]:
        harder = skill1
        easier = skill2
    elif diff2["score"] > diff1["score"]:
        harder = skill2
        easier = skill1
    else:
        harder = None
        easier = None
    
    comparison = {
        "skill1": skill1,
        "skill1_difficulty": diff1["difficulty"],
        "skill1_score": diff1["score"],
        "skill2": skill2,
        "skill2_difficulty": diff2["difficulty"],
        "skill2_score": diff2["score"],
        "score_difference": score_diff,
        "harder_skill": harder,
        "easier_skill": easier,
        "equal_difficulty": harder is None
    }
    
    return comparison


# Test the tool
if __name__ == "__main__":
    print("=" * 60)
    print("DIFFICULTY ESTIMATOR TOOL - TESTS")
    print("=" * 60)
    
    # Test 1: Easy skill
    print("\n--- Test 1: Easy Skill ---")
    result = estimate_difficulty("HTML basics", "beginner")
    print(f"Skill: {result['skill']}")
    print(f"Difficulty: {result['difficulty']} (Score: {result['score']})")
    print(f"Description: {result['description']}")
    print(f"Typical Hours: {result['typical_hours']}")
    print(f"Reasoning: {result['reasoning']}")
    
    # Test 2: Medium skill
    print("\n--- Test 2: Medium Skill ---")
    result = estimate_difficulty("React and JavaScript", "beginner")
    print(f"Skill: {result['skill']}")
    print(f"Difficulty: {result['difficulty']} (Score: {result['score']})")
    print(f"Typical Hours: {result['typical_hours']}")
    
    # Test 3: Hard skill
    print("\n--- Test 3: Hard Skill ---")
    result = estimate_difficulty("Machine Learning", "beginner")
    print(f"Skill: {result['skill']}")
    print(f"Difficulty: {result['difficulty']} (Score: {result['score']})")
    print(f"Typical Hours: {result['typical_hours']}")
    
    # Test 4: Same skill, different levels
    print("\n--- Test 4: Level Impact ---")
    print("Machine Learning at different levels:")
    for level in ["beginner", "intermediate", "advanced"]:
        result = estimate_difficulty("Machine Learning", level)
        print(f"  {level.capitalize()}: {result['difficulty']} (Score: {result['score']})")
    
    # Test 5: Compare two skills
    print("\n--- Test 5: Compare Skills ---")
    comparison = compare_difficulties("Python basics", "Quantum Computing", "beginner")
    print(f"Comparing: {comparison['skill1']} vs {comparison['skill2']}")
    print(f"Harder: {comparison['harder_skill']}")
    print(f"Score difference: {comparison['score_difference']}")
    
    # Test 6: Quick score function
    print("\n--- Test 6: Quick Score ---")
    score = get_difficulty_score("Data Science", "beginner")
    print(f"Data Science difficulty score: {score}/4")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)