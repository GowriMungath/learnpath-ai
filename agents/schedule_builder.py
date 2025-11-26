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
        self.model_name = 'gemini-2.5-pro'
    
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
        
        system_prompt = """You are a Schedule Builder Agent that creates realistic,
sustainable study schedules.

Create a weekly schedule that:
1. Distributes study time across the week
2. Includes specific activities for each session
3. Balances learning new content with practice and review
4. Includes breaks and rest days
5. Aligns with the curriculum modules
6. Is realistic and sustainable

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
          "activity": "Learn Python basics",
          "module": "Module 1",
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
        
        prompt = f"""Create a weekly study schedule:

Curriculum: {curriculum.get('skill')}
Total Modules: {curriculum.get('total_modules')}
Available Hours/Week: {hours_per_week}
Preferred Session Length: {session_length} hours
Preferred Days: {', '.join(preferred_days)}
Sessions per Week: {sessions_per_week}

Modules to cover:
{json.dumps([{'number': m.get('module_number'), 'title': m.get('title'), 'hours': m.get('estimated_hours')} for m in curriculum.get('modules', [])], indent=2)}

Create a balanced weekly schedule that progresses through the curriculum logically.
Include time for learning, practice, review, and projects.
Return ONLY valid JSON."""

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
            schedule['curriculum'] = curriculum.get('skill')
            schedule['created_date'] = datetime.now().strftime('%Y-%m-%d')
            schedule['session_length'] = session_length
            
            log_milestone(f"Schedule created: {schedule['sessions_per_week']} sessions/week")
            
            return schedule
            
        except Exception as e:
            print(f"Error building schedule: {e}")
            return self._create_fallback_schedule(hours_per_week, session_length, curriculum)
    
    def _create_fallback_schedule(self, hours_per_week: int, session_length: int, curriculum: dict) -> dict:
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
                        "activity": "Study session",
                        "type": "learning"
                    }]
                }
            ],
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