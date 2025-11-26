"""
Logger Utility
--------------
Enhanced logging for the LearnPath AI system with decision tracking.
Logs help us track what agents are doing and debug issues.
"""

import logging
import os
import json
from datetime import datetime

# Create logs directory if it doesn't exist
if not os.path.exists('logs'):
    os.makedirs('logs')

# Create a logger
logger = logging.getLogger('learnpath_ai')
logger.setLevel(logging.DEBUG)  # Capture all levels of logs

# Create formatters
detailed_formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

simple_formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)

# File handler - logs everything to a file
log_filename = f'logs/learnpath_{datetime.now().strftime("%Y%m%d")}.log'
file_handler = logging.FileHandler(log_filename)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(detailed_formatter)

# Console handler - shows important logs in terminal
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)  # Only show INFO and above in console
console_handler.setFormatter(simple_formatter)

# Add handlers to logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Decision log file for tracking agent decisions
decision_log_file = f'logs/decisions_{datetime.now().strftime("%Y%m%d")}.json'


def log_agent_action(agent_name, action, details=None):
    """
    Log an agent's action in a structured way.
    
    Args:
        agent_name (str): Name of the agent
        action (str): What the agent is doing
        details (dict, optional): Additional details about the action
    """
    message = f"[{agent_name}] {action}"
    if details:
        message += f" | Details: {details}"
    logger.info(message)


def log_agent_decision(agent_name, decision, reasoning=None, context=None):
    """
    Log an agent's decision with reasoning (Step 37 enhancement).
    
    Args:
        agent_name (str): Name of the agent
        decision (str): The decision made
        reasoning (str): Why the decision was made
        context (dict): Context information
    """
    decision_entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent_name,
        "decision": decision,
        "reasoning": reasoning,
        "context": context or {}
    }
    
    # Log to main log
    logger.info(f"[DECISION] {agent_name}: {decision}")
    if reasoning:
        logger.debug(f"[REASONING] {reasoning}")
    
    # Append to decision log file
    try:
        # Read existing decisions
        decisions = []
        if os.path.exists(decision_log_file):
            with open(decision_log_file, 'r') as f:
                decisions = json.load(f)
        
        # Add new decision
        decisions.append(decision_entry)
        
        # Write back
        with open(decision_log_file, 'w') as f:
            json.dump(decisions, f, indent=2)
    except Exception as e:
        logger.error(f"Error logging decision: {e}")


def log_tool_usage(tool_name, inputs, outputs=None):
    """
    Log when a tool is used.
    
    Args:
        tool_name (str): Name of the tool
        inputs (dict): Input parameters
        outputs (any, optional): Tool's output
    """
    logger.debug(f"[TOOL] {tool_name} called with inputs: {inputs}")
    if outputs:
        logger.debug(f"[TOOL] {tool_name} returned: {outputs}")


def log_error(component, error, context=None):
    """
    Log an error with context.
    
    Args:
        component (str): Which component had the error
        error (Exception): The error that occurred
        context (dict, optional): Additional context
    """
    message = f"[ERROR] {component}: {str(error)}"
    if context:
        message += f" | Context: {context}"
    logger.error(message, exc_info=True)


def log_milestone(milestone):
    """
    Log an important milestone in the process.
    
    Args:
        milestone (str): Description of the milestone
    """
    logger.info(f"🎯 MILESTONE: {milestone}")


# Test the logger
if __name__ == "__main__":
    print("Testing logger...\n")
    
    logger.info("Logger initialized successfully!")
    log_agent_action("GoalAnalyzer", "Starting goal analysis")
    log_tool_usage("difficulty_estimator", {"skill": "Python"}, "Medium")
    log_milestone("Goal analysis completed")
    
    print(f"\nLog file created at: {log_filename}")
    print("Check the logs folder to see the detailed log file!")