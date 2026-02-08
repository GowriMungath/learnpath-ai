"""
Schedule Builder Agent
----------------------
Creates realistic weekly schedules based on time availability and curriculum.
Includes study sessions, breaks, review periods, and project time.
"""

from google import genai
from dotenv import load_dotenv
import os
import json
import sys
from datetime import datetime, timedelta
from utils.logger import log_agent_action, log_milestone
from utils.observability import trace_agent_call

load_dotenv()


class ScheduleBuilderAgent:
    """
    Agent that creates personalized study schedules.
    """
    
    def __init__(self):
        """Initialize the Schedule Builder Agent"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found")
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'
    
    @trace_agent_call("ScheduleBuilder", "build_schedule")
    def build_schedule(
        self,
        curriculum: dict,
        hours_per_week: int = 10,
        preferred_days: list = None,
        session_length: int = 2
    ) -> dict:
        """
        Build a weekly study schedule.
        
        Args:
            curriculum (dict): The learning curriculum
            hours_per_week (int): Available study hours per week
            preferred_days (list): Preferred study days (e.g., ["Monday", "Wednesday"])
            session_length (int): Preferred session length in hours
            
        Returns:
            dict: Structured weekly schedule
        """
        
        log_agent_action("ScheduleBuilder", "Building schedule", 
                        {"hours_per_week": hours_per_week})
        
        if preferred_days is None:
            preferred_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        
        # Handle different curriculum data structures
        skill = None
        modules = []
        total_modules = 0
        
        if isinstance(curriculum, dict):
            # Check if curriculum is nested (curriculum.curriculum.skill)
            if 'curriculum' in curriculum and isinstance(curriculum['curriculum'], dict):
                nested_curriculum = curriculum['curriculum']
                skill = nested_curriculum.get('skill')
                modules = nested_curriculum.get('modules', [])
                total_modules = nested_curriculum.get('total_modules', len(modules))
            else:
                # Try direct access
                skill = curriculum.get('skill') or curriculum.get('subject') or curriculum.get('title')
                modules = curriculum.get('modules', [])
                total_modules = curriculum.get('total_modules', len(modules))
        
        # If skill is still None, try to extract from modules
        if not skill and modules:
            skill = modules[0].get('skill') if modules else "Unknown Subject"
        
        # Final fallback
        if not skill:
            skill = "Unknown Subject"
        
        system_prompt = """You are a Schedule Builder Agent that creates realistic,
sustainable study schedules for ANY subject or programming language.

CRITICAL: Always use the EXACT subject/skill provided in the user input. 
Never default to Python or any other language unless specifically requested.

Create a weekly schedule that:
1. Uses the SPECIFIC subject/skill mentioned (C++, JavaScript, Data Science, etc.)
2. References actual module titles and topics from the curriculum
3. Distributes study time across the week appropriately
4. Includes specific activities for each session using the provided curriculum
5. Balances learning new content with practice and review
6. Includes breaks and rest days
7. Is realistic and sustainable
8. Progresses through the curriculum modules in logical order

ALWAYS ensure activities mention the specific subject being studied, not generic terms.

Return JSON with this structure:
{
  "weekly_hours": number,
  "sessions_per_week": number,
  "schedule": [
    {
      "day": "Monday",
      "sessions": [
        {
          "time": "evening",
          "duration_hours": 2,
          "activity": "Learn [SPECIFIC SUBJECT] [specific topic from curriculum]",
          "module": "Module X: [actual module title]",
          "type": "learning/practice/review/project"
        }
      ]
    }
  ],
  "weekly_breakdown": {
    "learning_hours": number,
    "practice_hours": number,
    "review_hours": number,
    "project_hours": number
  }
}"""

        # Calculate sessions per week
        sessions_per_week = max(1, hours_per_week // session_length)
        
        # Extract detailed module information
        modules_detail = []
        estimated_total_hours = "Not specified"
        
        # Get estimated total hours from the right place
        if 'curriculum' in curriculum and isinstance(curriculum['curriculum'], dict):
            estimated_total_hours = curriculum['curriculum'].get('estimated_total_hours', 'Not specified')
        else:
            estimated_total_hours = curriculum.get('estimated_total_hours', 'Not specified')
        
        for m in modules:
            module_info = {
                'number': m.get('module_number'),
                'title': m.get('title'),
                'description': m.get('description'),
                'hours': m.get('estimated_hours'),
                'topics': [topic.get('topic') for topic in m.get('topics', [])]
            }
            modules_detail.append(module_info)
        
        prompt = f"""Create a weekly study schedule for learning {skill}.

IMPORTANT: This schedule is specifically for {skill}, NOT Python or any other language.

Curriculum Details:
- Subject: {skill}
- Total Modules: {total_modules}
- Estimated Total Hours: {estimated_total_hours}

Available Time:
- Hours per Week: {hours_per_week}
- Session Length: {session_length} hours
- Preferred Days: {', '.join(preferred_days)}
- Sessions per Week: {sessions_per_week}

Detailed Modules to Schedule:
{json.dumps(modules_detail, indent=2)}

REQUIREMENTS:
1. Create activities that are SPECIFIC to {skill}
2. Use the actual module titles and topics from above
3. Progress through modules logically (Module 1 → Module 2 → etc.)
4. Include specific {skill} concepts, not generic programming
5. Balance learning new concepts, practicing, and reviewing

Example activity format for {skill}:
- "Learn {skill} [specific topic from modules]"
- "Practice {skill} [specific skill from modules]"
- "Review {skill} [specific concepts from modules]"

Return ONLY valid JSON with the exact structure specified in the system prompt."""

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
            
            # Clean markdown
            if response_text.startswith('```json'):
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            schedule = json.loads(response_text)
            
            # Add metadata
            schedule['curriculum'] = skill
            schedule['created_date'] = datetime.now().strftime('%Y-%m-%d')
            schedule['session_length'] = session_length
            
            log_milestone(f"Schedule created: {schedule['sessions_per_week']} sessions/week")
            
            return schedule
            
        except Exception as e:
            print(f"Error building schedule: {e}", file=sys.stderr)
            return self._create_fallback_schedule(hours_per_week, session_length, skill)
    
    def _create_fallback_schedule(self, hours_per_week: int, session_length: int, skill: str) -> dict:
        """Create a basic schedule if API fails"""
        sessions = hours_per_week // session_length
        
        return {
            "weekly_hours": hours_per_week,
            "sessions_per_week": sessions,
            "schedule": [
                {
                    "day": "Monday",
                    "sessions": [{
                        "time": "evening",
                        "duration_hours": session_length,
                        "activity": f"Study {skill} fundamentals",
                        "module": "Module 1",
                        "type": "learning"
                    }]
                },
                {
                    "day": "Tuesday",
                    "sessions": [{
                        "time": "evening",
                        "duration_hours": session_length,
                        "activity": f"Practice {skill} exercises",
                        "module": "Module 1",
                        "type": "practice"
                    }]
                }
            ],
            "weekly_breakdown": {
                "learning_hours": session_length,
                "practice_hours": session_length,
                "review_hours": 0,
                "project_hours": 0
            },
            "curriculum": skill,
            "created_date": datetime.now().strftime('%Y-%m-%d'),
            "session_length": session_length,
            "error": "Used fallback schedule"
        }
    
    @trace_agent_call("ScheduleBuilder", "format_schedule")
    def format_schedule(self, schedule: dict) -> str:
        """
        Format schedule for display.
        
        Args:
            schedule (dict): Schedule data
            
        Returns:
            str: Formatted schedule
        """
        
        output = f"\n📅 WEEKLY STUDY SCHEDULE\n"
        output += "=" * 60 + "\n"
        output += f"Curriculum: {schedule.get('curriculum', 'N/A')}\n"
        output += f"Weekly Hours: {schedule['weekly_hours']}\n"
        output += f"Sessions per Week: {schedule['sessions_per_week']}\n"
        output += f"Session Length: {schedule.get('session_length', 'N/A')} hours\n\n"
        
        for day_schedule in schedule.get('schedule', []):
            day = day_schedule.get('day')
            sessions = day_schedule.get('sessions', [])
            
            if sessions:
                output += f"\n{day}:\n"
                for session in sessions:
                    output += f"  ⏰ {session.get('time', 'TBD').capitalize()}: "
                    output += f"{session.get('duration_hours')}h\n"
                    output += f"     📚 {session.get('activity')}\n"
                    output += f"     📖 {session.get('module', 'TBD')}\n"
                    output += f"     🏷️  Type: {session.get('type')}\n"
        
        # Weekly breakdown
        if 'weekly_breakdown' in schedule:
            output += f"\n\n📊 WEEKLY BREAKDOWN:\n"
            breakdown = schedule['weekly_breakdown']
            output += f"  Learning: {breakdown.get('learning_hours', 0)}h\n"
            output += f"  Practice: {breakdown.get('practice_hours', 0)}h\n"
            output += f"  Review: {breakdown.get('review_hours', 0)}h\n"
            output += f"  Projects: {breakdown.get('project_hours', 0)}h\n"
        
        return output
    
    @trace_agent_call("ScheduleBuilder", "generate_calendar")
    def generate_calendar(self, schedule: dict, weeks: int = 4) -> list:
        """
        Generate a calendar view for multiple weeks.
        
        Args:
            schedule (dict): Weekly schedule
            weeks (int): Number of weeks to generate
            
        Returns:
            list: Calendar entries for each week
        """
        
        calendar = []
        start_date = datetime.now()
        
        for week_num in range(weeks):
            week_start = start_date + timedelta(weeks=week_num)
            week_data = {
                "week": week_num + 1,
                "start_date": week_start.strftime('%Y-%m-%d'),
                "days": []
            }
            
            for day_schedule in schedule.get('schedule', []):
                day_name = day_schedule.get('day')
                # Find the date for this day
                days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                day_offset = days.index(day_name) if day_name in days else 0
                day_date = week_start + timedelta(days=day_offset)
                
                week_data['days'].append({
                    "date": day_date.strftime('%Y-%m-%d'),
                    "day": day_name,
                    "sessions": day_schedule.get('sessions', [])
                })
            
            calendar.append(week_data)
        
        return calendar


# Test the agent
if __name__ == "__main__":
    print("=" * 60)
    print("SCHEDULE BUILDER AGENT - TEST")
    print("=" * 60)
    
    # Create agent
    agent = ScheduleBuilderAgent()
    
    # Test curriculum data
    test_curriculum = {
        "skill": "Python Programming",
        "total_modules": 4,
        "modules": [
            {
                "module_number": 1,
                "title": "Python Basics",
                "estimated_hours": 20
            },
            {
                "module_number": 2,
                "title": "Data Structures",
                "estimated_hours": 25
            },
            {
                "module_number": 3,
                "title": "Functions and OOP",
                "estimated_hours": 30
            },
            {
                "module_number": 4,
                "title": "Projects",
                "estimated_hours": 25
            }
        ]
    }
    
    print("\n📝 Building schedule for:")
    print(f"Skill: {test_curriculum['skill']}")
    print(f"Modules: {test_curriculum['total_modules']}")
    print(f"Study Time: 10 hours/week")
    
    print("\n⏳ Creating schedule...\n")
    
    # Build schedule
    schedule = agent.build_schedule(
        curriculum=test_curriculum,
        hours_per_week=10,
        preferred_days=["Monday", "Wednesday", "Friday", "Saturday"],
        session_length=2
    )
    
    # Display schedule
    formatted = agent.format_schedule(schedule)
    print(formatted)
    
    # Generate 4-week calendar
    print("\n\n📆 4-WEEK CALENDAR:")
    print("=" * 60)
    calendar = agent.generate_calendar(schedule, weeks=4)
    for week in calendar[:2]:  # Show first 2 weeks
        print(f"\nWeek {week['week']} (Starting {week['start_date']}):")
        for day in week['days']:
            if day['sessions']:
                print(f"  {day['date']} ({day['day']}): {len(day['sessions'])} session(s)")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)