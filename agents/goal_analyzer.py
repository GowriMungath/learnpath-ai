"""
Goal Analysis Agent
-------------------
This agent analyzes user's learning goals and asks clarifying questions
to understand what they want to learn and how they prefer to learn it.
"""

from google import genai
from dotenv import load_dotenv
import os
import sys
import json
from utils.observability import trace_agent_call

# Load environment variables
load_dotenv()


class GoalAnalyzerAgent:
    """
    Agent that analyzes learning goals and gathers necessary information
    from the user to create a personalized learning path.
    """
    
    def __init__(self):
        """Initialize the Goal Analyzer Agent with Gemini API"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'

    @trace_agent_call("GoalAnalyzer", "analyze_goal")
    def analyze_goal(self, user_input):
        """
        Analyze the user's learning goal and extract key information.
        
        Args:
            user_input (str): The user's description of what they want to learn
            
        Returns:
            dict: Structured information about the learning goal
        """
        
        # System prompt that defines the agent's behavior
        system_prompt = """You are a Goal Analysis Agent for a learning path creator system.

Your job is to analyze what the user wants to learn and extract key information.

From the user's input, identify:
1. The main skill or topic they want to learn
2. Their current experience level (beginner/intermediate/advanced)
3. Their motivation or goal for learning this
4. Any specific areas of interest within the topic

Return your analysis in JSON format with these keys:
- skill: the main skill/topic
- level: their current level (beginner/intermediate/advanced)
- motivation: why they want to learn this
- specific_interests: list of specific areas they mentioned
- needs_clarification: boolean - true if you need more information

Be thorough but concise. If critical information is missing, set needs_clarification to true."""

        # Create the prompt for the API
        prompt = f"""Analyze this learning goal:

User Input: "{user_input}"

Provide your analysis in valid JSON format."""

        try:
            # Call Gemini API
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    'system_instruction': system_prompt,
                    'temperature': 0.7,
                }
            )
            
            # Extract the response text
            response_text = response.text.strip()
            
            # Try to parse as JSON
            # Sometimes the model wraps JSON in markdown code blocks
            if response_text.startswith('```json'):
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            analysis = json.loads(response_text)
            return analysis
            
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}", file=sys.stderr)  
            print(f"Raw response: {response_text}", file=sys.stderr)     
            # Return a basic structure if parsing fails
            return {
                "skill": "unknown",
                "level": "beginner",
                "motivation": "not specified",
                "specific_interests": [],
                "needs_clarification": True,
                "error": "Failed to parse response"
            }
        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            return {
                "error": str(e),
                "needs_clarification": True
            }
    
    @trace_agent_call("GoalAnalyzer", "generate_clarifying_questions")
    def generate_clarifying_questions(self, initial_analysis):
        """
        Generate follow-up questions if more information is needed.
        
        Args:
            initial_analysis (dict): The initial goal analysis
            
        Returns:
            list: List of clarifying questions to ask the user
        """
        
        system_prompt = """You are a Goal Analysis Agent helping to gather complete information 
about a user's learning goal.

Based on the initial analysis, generate 3-5 specific clarifying questions that will help 
create a better learning path. Focus on:
- Time commitment available
- Learning style preferences (videos, reading, hands-on practice)
- Any deadlines or target milestones
- Specific outcomes they want (build a project, get certified, etc.)
- Any constraints (budget, tools available, etc.)

Return questions as a JSON array of strings."""

        prompt = f"""Initial Analysis:
{json.dumps(initial_analysis, indent=2)}

Generate clarifying questions as a JSON array."""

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
            
            # Clean up markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            questions = json.loads(response_text)
            return questions
            
        except Exception as e:
            print(f"Error generating questions: {e}")
            # Return default questions if API fails
            return [
                "How many hours per week can you dedicate to learning?",
                "Do you prefer learning through videos, reading, or hands-on practice?",
                "Do you have a specific deadline or target date in mind?",
                "What would you like to be able to do after completing this learning path?"
            ]
    
    @trace_agent_call("GoalAnalyzer", "finalize_goal")
    def finalize_goal(self, initial_analysis, answers):
        """
        Combine initial analysis with user's answers to clarifying questions.
        
        Args:
            initial_analysis (dict): Initial goal analysis
            answers (dict): User's answers to clarifying questions
            
        Returns:
            dict: Complete goal specification ready for curriculum design
        """
        
        # Merge the information
        complete_goal = {
            **initial_analysis,
            "time_commitment": answers.get("hours_per_week", 5),
            "learning_style": answers.get("learning_style", "mixed"),
            "deadline": answers.get("deadline", None),
            "target_outcome": answers.get("target_outcome", "general knowledge"),
            "constraints": answers.get("constraints", [])
        }
        
        return complete_goal


# Example usage and testing
if __name__ == "__main__":
    """
    Test the Goal Analyzer Agent with a sample input
    """
    
    print("=== Goal Analyzer Agent Test ===\n")
    
    # Create the agent
    agent = GoalAnalyzerAgent()
    
    # Test input
    test_goal = "I want to learn Python programming because I want to switch careers into data science"
    
    print(f"User Input: {test_goal}\n")
    
    # Analyze the goal
    print("Analyzing goal...")
    analysis = agent.analyze_goal(test_goal)
    
    print("\nAnalysis Result:")
    print(json.dumps(analysis, indent=2))
    
    # If clarification is needed, generate questions
    if analysis.get("needs_clarification", False):
        print("\n--- Generating Clarifying Questions ---")
        questions = agent.generate_clarifying_questions(analysis)
        print("\nQuestions for user:")
        for i, question in enumerate(questions, 1):
            print(f"{i}. {question}")
        
        # Simulate user answers
        print("\n--- Simulating User Answers ---")
        sample_answers = {
            "hours_per_week": 10,
            "learning_style": "hands-on practice with some videos",
            "deadline": "3 months",
            "target_outcome": "Build a data analysis portfolio project"
        }
        
        # Finalize the goal
        final_goal = agent.finalize_goal(analysis, sample_answers)
        print("\nFinalized Goal:")
        print(json.dumps(final_goal, indent=2))
    
    print("\n=== Test Complete ===")