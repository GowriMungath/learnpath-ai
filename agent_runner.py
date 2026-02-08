#!/usr/bin/env python3
import sys
import json
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_goal_analyzer(data):
    """Run Goal Analyzer Agent"""
    # TODO: Replace with your actual agent import and logic
    from agents.goal_analyzer import GoalAnalyzerAgent
    
    agent = GoalAnalyzerAgent()
    result = agent.analyze_goal(data)
    return result

def run_curriculum_designer(data):
    """Run Curriculum Designer Agent"""
    # TODO: Replace with your actual agent import and logic
    from agents.curriculum_designer import CurriculumDesignerAgent
    
    agent = CurriculumDesignerAgent()
    result = agent.design_curriculum(data)
    return result

def run_resource_finder(data):
    """Run Resource Finder Agent"""
    # TODO: Replace with your actual agent import and logic
    from agents.resource_finder import ResourceFinderAgent
    
    agent = ResourceFinderAgent()
    result = agent.find_resources(data)
    return result

def run_schedule_builder(data):
    """Run Schedule Builder Agent"""
    # TODO: Replace with your actual agent import and logic
    from agents.schedule_builder import ScheduleBuilderAgent
    
    agent = ScheduleBuilderAgent()
    result = agent.build_schedule(data)
    return result

def main():
    """Main entry point for agent execution"""
    if len(sys.argv) < 3:
        error_response = {"error": "Missing arguments. Usage: agent_runner.py <agent_type> <json_data>"}
        print(json.dumps(error_response), file=sys.stderr)
        sys.exit(1)
    
    agent_type = sys.argv[1]
    try:
        input_data = json.loads(sys.argv[2])
    except json.JSONDecodeError as e:
        error_response = {"error": f"Invalid JSON input: {str(e)}"}
        print(json.dumps(error_response), file=sys.stderr)
        sys.exit(1)
    
    try:
        # Route to appropriate agent
        if agent_type == 'goal_analyzer':
            result = run_goal_analyzer(input_data)
        elif agent_type == 'curriculum_designer':
            result = run_curriculum_designer(input_data)
        elif agent_type == 'resource_finder':
            result = run_resource_finder(input_data)
        elif agent_type == 'schedule_builder':
            result = run_schedule_builder(input_data)
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        # Output result as JSON to stdout
        print(json.dumps(result))
        sys.exit(0)
        
    except Exception as e:
        error_response = {"error": str(e), "agent_type": agent_type}
        print(json.dumps(error_response), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()