"""
Resource Quality Scorer Tool
-----------------------------
Scores learning resources (courses, tutorials, articles) based on various
quality factors. Returns a score from 1-10.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import log_tool_usage
import re


# High-quality resource indicators
QUALITY_INDICATORS = {
    # Source reputation
    "reputable_sources": [
        "coursera", "udemy", "edx", "mit", "stanford", "harvard",
        "freecodecamp", "codecademy", "pluralsight", "linkedin learning",
        "udacity", "khan academy", "youtube.com/watch", "medium.com",
        "official documentation", "mdn", "w3schools"
    ],
    
    # Content type preferences
    "preferred_types": [
        "interactive", "hands-on", "project-based", "tutorial",
        "course", "workshop", "bootcamp"
    ],
    
    # Quality keywords
    "quality_keywords": [
        "updated", "2024", "2023", "comprehensive", "complete",
        "beginner-friendly", "step-by-step", "practical", "real-world"
    ],
    
    # Warning signs (lower quality)
    "warning_signs": [
        "outdated", "2015", "2016", "incomplete", "broken",
        "no longer maintained", "deprecated"
    ]
}


def score_resource(
    title: str,
    source: str = "",
    description: str = "",
    resource_type: str = "article",
    type: str=None,
    year: int = None,
    has_exercises: bool = False,
    is_free: bool = True
) -> dict:
    """
    Score a learning resource based on quality factors.
    
    Args:
        title (str): Resource title
        source (str): Source/platform (e.g., "Coursera", "YouTube")
        description (str): Resource description
        resource_type (str): Type (course/tutorial/article/video/book)
        year (int): Publication year
        has_exercises (bool): Whether it includes practice exercises
        is_free (bool): Whether the resource is free
        
    Returns:
        dict: Score (1-10) and breakdown of scoring factors
    """

    if type is not None and resource_type is None:
        resource_type = type
    if resource_type is None:
        resource_type = "article"
    
    score = 5.0  # Start with base score
    factors = []
    
    # Combine all text for analysis
    all_text = f"{title} {source} {description}".lower()
    
    # Factor 1: Source Reputation (+2 points)
    if any(src in source.lower() for src in QUALITY_INDICATORS["reputable_sources"]):
        score += 2
        factors.append("Reputable source (+2)")
    elif any(src in all_text for src in QUALITY_INDICATORS["reputable_sources"]):
        score += 1.5
        factors.append("Known platform (+1.5)")
    
    # Factor 2: Resource Type (+1.5 points)
    type_lower = resource_type.lower()
    if type_lower in ["course", "bootcamp", "program"]:
        score += 1.5
        factors.append("Comprehensive course format (+1.5)")
    elif type_lower in ["tutorial", "workshop"]:
        score += 1
        factors.append("Practical tutorial format (+1)")
    elif any(pref in all_text for pref in QUALITY_INDICATORS["preferred_types"]):
        score += 0.5
        factors.append("Good content type (+0.5)")
    
    # Factor 3: Recency (+1 point)
    current_year = 2024
    if year:
        if year >= current_year - 1:
            score += 1
            factors.append(f"Very recent ({year}) (+1)")
        elif year >= current_year - 3:
            score += 0.5
            factors.append(f"Recent ({year}) (+0.5)")
        elif year < current_year - 5:
            score -= 1
            factors.append(f"Outdated ({year}) (-1)")
    elif any(y in all_text for y in ["2024", "2023"]):
        score += 0.7
        factors.append("Recently updated (+0.7)")
    
    # Factor 4: Quality Keywords (+1 point)
    quality_count = sum(1 for kw in QUALITY_INDICATORS["quality_keywords"] if kw in all_text)
    if quality_count >= 3:
        score += 1
        factors.append(f"High-quality indicators ({quality_count}) (+1)")
    elif quality_count >= 1:
        score += 0.5
        factors.append(f"Quality indicators ({quality_count}) (+0.5)")
    
    # Factor 5: Has Exercises (+1 point)
    if has_exercises:
        score += 1
        factors.append("Includes practice exercises (+1)")
    elif any(word in all_text for word in ["exercise", "practice", "project", "hands-on"]):
        score += 0.7
        factors.append("Mentions practice/projects (+0.7)")
    
    # Factor 6: Free Access (+0.5 points)
    if is_free:
        score += 0.5
        factors.append("Free access (+0.5)")
    
    # Penalty: Warning Signs (-1 to -2 points)
    warning_count = sum(1 for ws in QUALITY_INDICATORS["warning_signs"] if ws in all_text)
    if warning_count > 0:
        penalty = min(warning_count * 0.5, 2)
        score -= penalty
        factors.append(f"Warning signs ({warning_count}) (-{penalty})")
    
    # Ensure score is between 1 and 10
    score = max(1, min(10, score))
    
    # Determine quality tier
    if score >= 8:
        quality_tier = "Excellent"
    elif score >= 6.5:
        quality_tier = "Good"
    elif score >= 5:
        quality_tier = "Average"
    elif score >= 3:
        quality_tier = "Below Average"
    else:
        quality_tier = "Poor"
    
    result = {
        "title": title,
        "source": source,
        "score": round(score, 1),
        "quality_tier": quality_tier,
        "resource_type": resource_type,
        "factors": factors,
        "recommendation": (
            "Highly recommended!" if score >= 8
            else "Worth considering" if score >= 6
            else "Consider alternatives if available" if score >= 4
            else "Not recommended"
        )
    }
    
    # Log the tool usage
    log_tool_usage(
        tool_name="resource_scorer",
        inputs={"title": title, "source": source, "type": resource_type},
        outputs=result
    )
    
    return result


def rank_resources(resources: list) -> list:
    """
    Score and rank multiple resources.
    
    Args:
        resources (list): List of resource dictionaries
        
    Returns:
        list: Resources sorted by score (highest first)
    """
    
    scored_resources = []
    
    for resource in resources:
        score_result = score_resource(
            title=resource.get("title", ""),
            source=resource.get("source", ""),
            description=resource.get("description", ""),
            resource_type=resource.get("type", "article"),
            year=resource.get("year"),
            has_exercises=resource.get("has_exercises", False),
            is_free=resource.get("is_free", True)
        )
        scored_resources.append(score_result)
    
    # Sort by score (highest first)
    scored_resources.sort(key=lambda x: x["score"], reverse=True)
    
    return scored_resources


def filter_by_quality(resources: list, min_score: float = 6.0) -> list:
    """
    Filter resources to only include those above a quality threshold.
    
    Args:
        resources (list): List of resource dictionaries
        min_score (float): Minimum quality score (1-10)
        
    Returns:
        list: Filtered and ranked resources
    """
    
    ranked = rank_resources(resources)
    filtered = [r for r in ranked if r["score"] >= min_score]
    
    return filtered


# Test the tool
if __name__ == "__main__":
    print("=" * 60)
    print("RESOURCE QUALITY SCORER - TESTS")
    print("=" * 60)
    
    # Test 1: High-quality resource
    print("\n--- Test 1: High-Quality Resource ---")
    result = score_resource(
        title="Complete Python Bootcamp 2024",
        source="Udemy",
        description="Comprehensive hands-on course with projects",
        resource_type="course",
        year=2024,
        has_exercises=True,
        is_free=False
    )
    print(f"Title: {result['title']}")
    print(f"Score: {result['score']}/10 ({result['quality_tier']})")
    print(f"Factors: {', '.join(result['factors'])}")
    print(f"Recommendation: {result['recommendation']}")
    
    # Test 2: Average resource
    print("\n--- Test 2: Average Resource ---")
    result = score_resource(
        title="Python Tutorial",
        source="Random Blog",
        description="Basic Python introduction",
        resource_type="article",
        year=2020,
        has_exercises=False,
        is_free=True
    )
    print(f"Score: {result['score']}/10 ({result['quality_tier']})")
    
    # Test 3: Outdated resource
    print("\n--- Test 3: Outdated Resource ---")
    result = score_resource(
        title="JavaScript Guide",
        source="Old Tutorial Site",
        description="Outdated JavaScript tutorial from 2015",
        resource_type="article",
        year=2015,
        has_exercises=False,
        is_free=True
    )
    print(f"Score: {result['score']}/10 ({result['quality_tier']})")
    
    # Test 4: Rank multiple resources
    print("\n--- Test 4: Ranking Multiple Resources ---")
    test_resources = [
        {
            "title": "Data Science with Python",
            "source": "Coursera",
            "description": "Project-based course",
            "type": "course",
            "year": 2024,
            "has_exercises": True,
            "is_free": False
        },
        {
            "title": "Python Basics",
            "source": "YouTube",
            "description": "Quick tutorial",
            "type": "video",
            "year": 2023,
            "has_exercises": False,
            "is_free": True
        },
        {
            "title": "Old Python Guide",
            "source": "Personal Blog",
            "description": "Outdated tutorial",
            "type": "article",
            "year": 2016,
            "has_exercises": False,
            "is_free": True
        }
    ]
    
    ranked = rank_resources(test_resources)
    print("Ranked Resources:")
    for i, resource in enumerate(ranked, 1):
        print(f"  {i}. {resource['title']}: {resource['score']}/10 ({resource['quality_tier']})")
    
    # Test 5: Filter by quality
    print("\n--- Test 5: Filter High-Quality Resources ---")
    filtered = filter_by_quality(test_resources, min_score=6.5)
    print(f"Resources scoring 6.5 or higher: {len(filtered)}")
    for resource in filtered:
        print(f"  - {resource['title']}: {resource['score']}/10")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)