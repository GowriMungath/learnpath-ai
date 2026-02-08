"""
Resource Finder Agent
---------------------
Finds and curates high-quality learning resources for each module/topic.
Uses web search and quality scoring to recommend best resources.
"""

from google import genai
from dotenv import load_dotenv
import sys
import os
import json
from utils.logger import log_agent_action, log_milestone
from tools.resource_scorer import score_resource, rank_resources
from utils.observability import trace_agent_call

load_dotenv()


class ResourceFinderAgent:
    """
    Agent that finds and evaluates learning resources.
    For now, simulates resource finding (we'll add real web search later).
    """
    
    def __init__(self):
        """Initialize the Resource Finder Agent"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found")
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'
    
    @trace_agent_call("ResourceFinder", "find_resources")
    def find_resources(self, data: dict) -> dict:
        """
        Find resources based on curriculum or skill.
        
        Args:
            data (dict): Contains curriculum or skill information
            
        Returns:
            dict: Curated list of resources with scores
        """
        
        # Extract skill name from various possible locations
        skill = None
        if 'skill' in data:
            skill = data['skill']
        elif 'curriculum' in data:
            if isinstance(data['curriculum'], list) and len(data['curriculum']) > 0:
                skill = data['curriculum'][0].get('skill', 'Unknown')
            elif isinstance(data['curriculum'], dict):
                skill = data['curriculum'].get('skill', 'Unknown')
        
        if not skill:
            skill = 'Unknown'
        
        learning_style = data.get('learningStyle', 'mixed')
        
        log_agent_action("ResourceFinder", "Finding resources", 
                        {"skill": skill})
        
        system_prompt = """You are a Resource Finder Agent that recommends 
    high-quality learning resources.

    Based on the skill and user's learning style, suggest 5-7 specific 
    learning resources. For each resource, provide:
    - title: Resource name
    - source: Platform/website (e.g., Coursera, YouTube, FreeCodeCamp)
    - type: course/tutorial/article/video/book/documentation
    - description: Brief description (1-2 sentences)
    - url_hint: What to search for (not actual URL)
    - year: Publication year (2023 or 2024 preferred)
    - has_exercises: true/false
    - is_free: true/false
    - difficulty: beginner/intermediate/advanced

    Prioritize:
    - Recent resources (2023-2024)
    - Reputable platforms
    - Resources matching the learning style
    - Free resources when possible
    - Resources with hands-on practice

    Return ONLY valid JSON array of resources, no markdown."""

        prompt = f"""Find learning resources for:

    Skill: {skill}
    Learning Style: {learning_style}

    Suggest 5-7 high-quality resources specifically for learning {skill}."""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    'system_instruction': system_prompt,
                    'temperature': 0.8,
                }
            )
            
            response_text = response.text.strip()
            
            # Clean markdown
            if response_text.startswith('```json'):
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            resources_list = json.loads(response_text)
            
            # Score each resource
            scored_resources = []
            for resource in resources_list:
                scored = score_resource(
                    title=resource.get('title', ''),
                    source=resource.get('source', ''),
                    description=resource.get('description', ''),
                    resource_type=resource.get('type', 'article'),
                    year=resource.get('year'),
                    has_exercises=resource.get('has_exercises', False),
                    is_free=resource.get('is_free', True)
                )
                resource['quality_score'] = scored['score']
                resource['quality_tier'] = scored['quality_tier']
                resource['recommendation'] = scored['recommendation']
                scored_resources.append(resource)
            
            # Sort by quality score
            scored_resources.sort(key=lambda x: x['quality_score'], reverse=True)
            
            result = {
                "module": None,
                "resources": scored_resources,
                "total_found": len(scored_resources),
                "high_quality_count": len([r for r in scored_resources if r['quality_score'] >= 7])
            }
            
            log_milestone(f"Found {len(scored_resources)} resources for {skill}")
            
            return result
            
        except Exception as e:
            print(f"Error finding resources: {e}", file=sys.stderr)
            return self._create_fallback_resources({"title": skill})
    
    def _create_fallback_resources(self, module: dict) -> dict:
        """Create fallback resources if API fails"""
        return {
            "module": module.get('title', 'Unknown'),
            "resources": [
                {
                    "title": f"{module.get('title')} Tutorial",
                    "source": "Generic Platform",
                    "type": "tutorial",
                    "description": "Basic tutorial for this module",
                    "quality_score": 6.0,
                    "quality_tier": "Average",
                    "is_free": True
                }
            ],
            "total_found": 1,
            "high_quality_count": 0,
            "error": "Used fallback resources"
        }
    
    @trace_agent_call("ResourceFinder", "find_resources_for_curriculum")
    def find_resources_for_curriculum(self, curriculum: dict, learning_style: str = "mixed") -> dict:
        """
        Find resources for all modules in a curriculum.
        
        Args:
            curriculum (dict): Complete curriculum
            learning_style (str): Learning style preference
            
        Returns:
            dict: Resources organized by module
        """
        
        log_agent_action("ResourceFinder", "Finding resources for full curriculum")
        
        all_resources = {}
        
        for module in curriculum.get('modules', []):
            module_num = module.get('module_number')
            print(f"\n🔍 Finding resources for Module {module_num}: {module.get('title')}...")
            
            resources = self.find_resources(module, learning_style)
            all_resources[f"module_{module_num}"] = resources
            
            # Wait to avoid rate limits
            import time
            time.sleep(2)
        
        return {
            "curriculum": curriculum.get('skill'),
            "total_modules": len(all_resources),
            "resources_by_module": all_resources
        }
    
    @trace_agent_call("ResourceFinder", "get_top_resources")
    def get_top_resources(self, resources_data: dict, top_n: int = 3) -> list:
        """
        Get top N resources from resources data.
        
        Args:
            resources_data (dict): Resources for a module
            top_n (int): Number of top resources to return
            
        Returns:
            list: Top rated resources
        """
        
        all_resources = resources_data.get('resources', [])
        return all_resources[:top_n]
    
    @trace_agent_call("ResourceFinder", "format_resources")
    def format_resources(self, resources_data: dict) -> str:
        """
        Format resources for display.
        
        Args:
            resources_data (dict): Resources data
            
        Returns:
            str: Formatted string
        """
        
        output = f"\n📚 RESOURCES FOR: {resources_data['module']}\n"
        output += "=" * 60 + "\n"
        output += f"Total Found: {resources_data['total_found']}\n"
        output += f"High Quality (7+): {resources_data['high_quality_count']}\n\n"
        
        for i, resource in enumerate(resources_data['resources'], 1):
            output += f"{i}. {resource['title']}\n"
            output += f"   Source: {resource['source']} | Type: {resource['type']}\n"
            output += f"   Quality: {resource['quality_score']}/10 ({resource['quality_tier']})\n"
            output += f"   Free: {'Yes' if resource.get('is_free') else 'No'} | "
            output += f"Exercises: {'Yes' if resource.get('has_exercises') else 'No'}\n"
            output += f"   {resource['description']}\n\n"
        
        return output


# Test the agent
if __name__ == "__main__":
    print("=" * 60)
    print("RESOURCE FINDER AGENT - TEST")
    print("=" * 60)
    
    # Create agent
    agent = ResourceFinderAgent()
    
    # Test module data
    test_module = {
        "module_number": 1,
        "title": "Python Fundamentals",
        "description": "Learn Python basics including syntax, data types, and control flow",
        "topics": [
            {"topic": "Variables and Data Types", "estimated_hours": 3},
            {"topic": "Control Flow", "estimated_hours": 4},
            {"topic": "Functions", "estimated_hours": 5}
        ],
        "estimated_hours": 20
    }
    
    print("\n📝 Finding resources for:")
    print(f"Module: {test_module['title']}")
    print(f"Topics: {', '.join([t['topic'] for t in test_module['topics']])}")
    
    print("\n⏳ Searching for resources...\n")
    
    # Find resources
    resources = agent.find_resources(test_module, "hands-on projects")
    
    # Display results
    formatted = agent.format_resources(resources)
    print(formatted)
    
    # Show top 3
    print("\n🏆 TOP 3 RECOMMENDED:")
    top_resources = agent.get_top_resources(resources, 3)
    for i, res in enumerate(top_resources, 1):
        print(f"{i}. {res['title']} ({res['quality_score']}/10)")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)