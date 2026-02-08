"""
Curriculum Designer Agent
--------------------------
Breaks down learning goals into structured modules and topics.
Creates a logical learning path with prerequisites and milestones.
"""

from google import genai
from dotenv import load_dotenv
import os
import sys
import json
from utils.logger import log_agent_action, log_milestone
from tools.difficulty_estimator import estimate_difficulty
from tools.time_calculator import calculate_learning_time
from utils.observability import trace_agent_call


load_dotenv()


class CurriculumDesignerAgent:
    """
    Agent that designs structured learning curricula by breaking down
    skills into modules, topics, and learning objectives.
    """
    
    def __init__(self):
        """Initialize the Curriculum Designer Agent"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found")
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'
    
    @trace_agent_call("CurriculumDesigner", "design_curriculum")
    def design_curriculum(self, goal_data: dict) -> dict:
        """
        Design a complete curriculum based on the user's learning goal.
        
        Args:
            goal_data (dict): Complete goal information from Goal Analyzer
            
        Returns:
            dict: Structured curriculum with modules and topics
        """
        
        log_agent_action("CurriculumDesigner", "Designing curriculum", 
                        {"skill": goal_data.get("skill")})
        
        # Get difficulty assessment
        difficulty = estimate_difficulty(
            goal_data.get("skill", ""),
            goal_data.get("level", "beginner")
        )
        
        # Get time estimate
        time_est = calculate_learning_time(
            goal_data.get("skill", ""),
            goal_data.get("level", "beginner"),
            goal_data.get("time_commitment", 5)
        )
        
        system_prompt = """You are a Curriculum Designer Agent specializing in creating 
structured learning paths.

Your job is to break down a learning goal into:
1. Main modules (4-8 major sections)
2. Topics within each module (3-6 topics per module)
3. Learning objectives for each topic
4. Estimated time for each module
5. Prerequisites and dependencies

Design curricula that are:
- Logically sequenced (fundamentals → intermediate → advanced)
- Practical and outcome-focused
- Realistic in scope and time estimates
- Include milestone projects

Return your curriculum design in JSON format with this structure:
{
  "skill": "skill name",
  "total_modules": number,
  "estimated_total_hours": number,
  "modules": [
    {
      "module_number": 1,
      "title": "Module title",
      "description": "What this module covers",
      "estimated_hours": number,
      "topics": [
        {
          "topic": "Topic name",
          "learning_objectives": ["objective 1", "objective 2"],
          "estimated_hours": number
        }
      ],
      "milestone_project": "Project description",
      "prerequisites": ["prerequisite 1"]
    }
  ]
}"""

        prompt = f"""Design a comprehensive learning curriculum for:

Skill: {goal_data.get('skill')}
Current Level: {goal_data.get('level')}
Target Outcome: {goal_data.get('target_outcome', 'general proficiency')}
Time Commitment: {goal_data.get('time_commitment', 5)} hours/week
Deadline: {goal_data.get('deadline', 'flexible')}
Learning Style: {goal_data.get('learning_style', 'mixed')}
Specific Interests: {', '.join(goal_data.get('specific_interests', []))}

Difficulty Assessment: {difficulty['difficulty']} ({difficulty['description']})
Estimated Total Time: {time_est['total_hours_needed']} hours over {time_est['estimated_weeks']} weeks

Design a curriculum that:
- Matches their current level
- Achieves their target outcome
- Fits their time constraints
- Emphasizes their specific interests
- Includes practical projects

Return ONLY valid JSON, no markdown formatting."""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    'system_instruction': system_prompt,
                    'temperature': 0.7,
                }
            )
            
            response_text = response.text.strip()
            
            # Clean markdown formatting
            if response_text.startswith('```json'):
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            curriculum = json.loads(response_text)
            
            # Add metadata
            curriculum['goal_data'] = goal_data
            curriculum['difficulty_assessment'] = difficulty
            curriculum['time_estimate'] = time_est
            
            log_milestone(f"Curriculum designed: {curriculum['total_modules']} modules")
            
            return curriculum
            
        except Exception as e:
            print(f"Error designing curriculum: {e}", file=sys.stderr) 
            # Return a basic fallback curriculum
            return self._create_fallback_curriculum(goal_data)
    
    def _create_fallback_curriculum(self, goal_data: dict) -> dict:
        """Create a basic curriculum if API fails"""
        return {
            "skill": goal_data.get("skill", "Unknown"),
            "total_modules": 4,
            "estimated_total_hours": 100,
            "modules": [
                {
                    "module_number": 1,
                    "title": "Foundations",
                    "description": "Basic concepts and setup",
                    "estimated_hours": 20,
                    "topics": [
                        {
                            "topic": "Getting Started",
                            "learning_objectives": ["Set up environment", "Understand basics"],
                            "estimated_hours": 5
                        }
                    ],
                    "milestone_project": "Complete a simple beginner project",
                    "prerequisites": []
                }
            ],
            "error": "Used fallback curriculum due to API error"
        }
    
    @trace_agent_call("CurriculumDesigner", "get_module_summary")
    def get_module_summary(self, curriculum: dict) -> str:
        """
        Generate a human-readable summary of the curriculum.
        
        Args:
            curriculum (dict): Curriculum data
            
        Returns:
            str: Formatted summary
        """
        
        summary = f"\n📚 CURRICULUM: {curriculum['skill']}\n"
        summary += "=" * 60 + "\n\n"
        summary += f"Total Modules: {curriculum['total_modules']}\n"
        summary += f"Estimated Time: {curriculum['estimated_total_hours']} hours\n\n"
        
        for module in curriculum['modules']:
            summary += f"\nModule {module['module_number']}: {module['title']}\n"
            summary += f"  Description: {module['description']}\n"
            summary += f"  Time: {module['estimated_hours']} hours\n"
            summary += f"  Topics: {len(module['topics'])}\n"
            
            for topic in module['topics']:
                summary += f"    • {topic['topic']} ({topic['estimated_hours']}h)\n"
            
            if module.get('milestone_project'):
                summary += f"  🎯 Project: {module['milestone_project']}\n"
        
        return summary


# Test the agent
if __name__ == "__main__":
    print("=" * 60)
    print("CURRICULUM DESIGNER AGENT - TEST")
    print("=" * 60)
    
    # Create agent
    agent = CurriculumDesignerAgent()
    
    # Test goal data
    test_goal = {
        "skill": "Python Programming",
        "level": "beginner",
        "motivation": "Career change to data science",
        "specific_interests": ["data analysis", "automation"],
        "time_commitment": 10,
        "learning_style": "hands-on projects",
        "deadline": "3 months",
        "target_outcome": "Build data analysis portfolio"
    }
    
    print("\n📝 Designing curriculum for:")
    print(json.dumps(test_goal, indent=2))
    
    print("\n⏳ Generating curriculum (this may take a moment)...\n")
    
    # Design curriculum
    curriculum = agent.design_curriculum(test_goal)
    
    # Display summary
    summary = agent.get_module_summary(curriculum)
    print(summary)
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)