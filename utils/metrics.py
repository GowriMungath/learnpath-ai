"""
Metrics Collector
-----------------
Collects and stores metrics about agent performance.
Tracks agent calls, response times, success rates, etc.
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict


class MetricsCollector:
    """
    Collects and aggregates metrics from the multi-agent system.
    """
    
    def __init__(self, metrics_file: str = "logs/metrics.json"):
        """
        Initialize metrics collector.
        
        Args:
            metrics_file (str): File to store metrics
        """
        self.metrics_file = metrics_file
        self.metrics = self._load_metrics()
        self._ensure_logs_directory()
    
    def _ensure_logs_directory(self):
        """Create logs directory if needed"""
        logs_dir = os.path.dirname(self.metrics_file)
        if logs_dir and not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
    
    def _load_metrics(self) -> Dict:
        """Load metrics from file"""
        if os.path.exists(self.metrics_file):
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading metrics: {e}")
                return self._create_empty_metrics()
        return self._create_empty_metrics()
    
    def _create_empty_metrics(self) -> Dict:
        """Create empty metrics structure"""
        return {
            "last_updated": datetime.now().isoformat(),
            "agent_metrics": {},
            "tool_metrics": {},
            "system_metrics": {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "total_response_time_seconds": 0,
                "learning_paths_created": 0,
                "study_sessions_logged": 0
            },
            "time_series": []
        }
    
    def _save_metrics(self):
        """Save metrics to file"""
        try:
            self.metrics["last_updated"] = datetime.now().isoformat()
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            print(f"Error saving metrics: {e}")
    
    # Agent Metrics
    
    def record_agent_call(
        self,
        agent_name: str,
        operation: str,
        duration_seconds: float,
        success: bool,
        error: str = None
    ):
        """
        Record an agent call.
        
        Args:
            agent_name (str): Name of the agent
            operation (str): Operation performed
            duration_seconds (float): Time taken
            success (bool): Whether it succeeded
            error (str): Error message if failed
        """
        if agent_name not in self.metrics["agent_metrics"]:
            self.metrics["agent_metrics"][agent_name] = {
                "total_calls": 0,
                "successful_calls": 0,
                "failed_calls": 0,
                "total_time_seconds": 0,
                "average_time_seconds": 0,
                "operations": {},
                "errors": []
            }
        
        agent = self.metrics["agent_metrics"][agent_name]
        
        # Update counts
        agent["total_calls"] += 1
        if success:
            agent["successful_calls"] += 1
        else:
            agent["failed_calls"] += 1
            if error:
                agent["errors"].append({
                    "timestamp": datetime.now().isoformat(),
                    "operation": operation,
                    "error": error
                })
                # Keep only last 10 errors
                agent["errors"] = agent["errors"][-10:]
        
        # Update timing
        agent["total_time_seconds"] += duration_seconds
        agent["average_time_seconds"] = agent["total_time_seconds"] / agent["total_calls"]
        
        # Track operation
        if operation not in agent["operations"]:
            agent["operations"][operation] = {
                "count": 0,
                "success_count": 0,
                "total_time": 0
            }
        
        op = agent["operations"][operation]
        op["count"] += 1
        if success:
            op["success_count"] += 1
        op["total_time"] += duration_seconds
        
        # Update system metrics
        self.metrics["system_metrics"]["total_requests"] += 1
        if success:
            self.metrics["system_metrics"]["successful_requests"] += 1
        else:
            self.metrics["system_metrics"]["failed_requests"] += 1
        self.metrics["system_metrics"]["total_response_time_seconds"] += duration_seconds
        
        self._save_metrics()
    
    def get_agent_metrics(self, agent_name: str) -> Optional[Dict]:
        """
        Get metrics for a specific agent.
        
        Args:
            agent_name (str): Agent name
            
        Returns:
            dict: Agent metrics or None
        """
        return self.metrics["agent_metrics"].get(agent_name)
    
    # Tool Metrics
    
    def record_tool_usage(
        self,
        tool_name: str,
        duration_seconds: float,
        success: bool
    ):
        """
        Record tool usage.
        
        Args:
            tool_name (str): Tool name
            duration_seconds (float): Execution time
            success (bool): Whether it succeeded
        """
        if tool_name not in self.metrics["tool_metrics"]:
            self.metrics["tool_metrics"][tool_name] = {
                "total_uses": 0,
                "successful_uses": 0,
                "failed_uses": 0,
                "total_time_seconds": 0,
                "average_time_seconds": 0
            }
        
        tool = self.metrics["tool_metrics"][tool_name]
        
        tool["total_uses"] += 1
        if success:
            tool["successful_uses"] += 1
        else:
            tool["failed_uses"] += 1
        
        tool["total_time_seconds"] += duration_seconds
        tool["average_time_seconds"] = tool["total_time_seconds"] / tool["total_uses"]
        
        self._save_metrics()
    
    def get_tool_metrics(self, tool_name: str) -> Optional[Dict]:
        """Get metrics for a specific tool"""
        return self.metrics["tool_metrics"].get(tool_name)
    
    # System Metrics
    
    def record_learning_path_created(self):
        """Record that a learning path was created"""
        self.metrics["system_metrics"]["learning_paths_created"] += 1
        self._record_time_series_event("learning_path_created")
        self._save_metrics()
    
    def record_study_session(self, hours: float):
        """Record a study session"""
        self.metrics["system_metrics"]["study_sessions_logged"] += 1
        self._record_time_series_event("study_session", {"hours": hours})
        self._save_metrics()
    
    def _record_time_series_event(self, event_type: str, data: Dict = None):
        """Record a time-series event"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data or {}
        }
        
        self.metrics["time_series"].append(event)
        
        # Keep only last 1000 events
        if len(self.metrics["time_series"]) > 1000:
            self.metrics["time_series"] = self.metrics["time_series"][-1000:]
    
    def get_system_metrics(self) -> Dict:
        """Get overall system metrics"""
        return self.metrics["system_metrics"]
    
    # Analysis Methods
    
    def get_success_rate(self) -> float:
        """Calculate overall success rate"""
        total = self.metrics["system_metrics"]["total_requests"]
        successful = self.metrics["system_metrics"]["successful_requests"]
        
        if total == 0:
            return 0.0
        
        return (successful / total) * 100
    
    def get_average_response_time(self) -> float:
        """Calculate average response time"""
        total_time = self.metrics["system_metrics"]["total_response_time_seconds"]
        total_requests = self.metrics["system_metrics"]["total_requests"]
        
        if total_requests == 0:
            return 0.0
        
        return total_time / total_requests
    
    def get_top_agents_by_calls(self, limit: int = 5) -> List[tuple]:
        """
        Get top agents by number of calls.
        
        Args:
            limit (int): Number of results
            
        Returns:
            list: List of (agent_name, call_count) tuples
        """
        agents = [
            (name, metrics["total_calls"])
            for name, metrics in self.metrics["agent_metrics"].items()
        ]
        
        agents.sort(key=lambda x: x[1], reverse=True)
        return agents[:limit]
    
    def get_slowest_agents(self, limit: int = 5) -> List[tuple]:
        """
        Get slowest agents by average response time.
        
        Args:
            limit (int): Number of results
            
        Returns:
            list: List of (agent_name, avg_time) tuples
        """
        agents = [
            (name, metrics["average_time_seconds"])
            for name, metrics in self.metrics["agent_metrics"].items()
        ]
        
        agents.sort(key=lambda x: x[1], reverse=True)
        return agents[:limit]
    
    def get_agent_success_rates(self) -> Dict[str, float]:
        """Get success rate for each agent"""
        rates = {}
        
        for agent_name, metrics in self.metrics["agent_metrics"].items():
            total = metrics["total_calls"]
            successful = metrics["successful_calls"]
            
            if total > 0:
                rates[agent_name] = (successful / total) * 100
            else:
                rates[agent_name] = 0.0
        
        return rates
    
    def get_summary(self) -> Dict:
        """Get a summary of all metrics"""
        system = self.metrics["system_metrics"]
        
        return {
            "system": {
                "total_requests": system["total_requests"],
                "success_rate": round(self.get_success_rate(), 2),
                "avg_response_time": round(self.get_average_response_time(), 3),
                "learning_paths_created": system["learning_paths_created"],
                "study_sessions_logged": system["study_sessions_logged"]
            },
            "agents": {
                "total_agents": len(self.metrics["agent_metrics"]),
                "top_agents": self.get_top_agents_by_calls(3),
                "success_rates": self.get_agent_success_rates()
            },
            "tools": {
                "total_tools": len(self.metrics["tool_metrics"]),
                "most_used": self._get_top_tools(3)
            }
        }
    
    def _get_top_tools(self, limit: int) -> List[tuple]:
        """Get most used tools"""
        tools = [
            (name, metrics["total_uses"])
            for name, metrics in self.metrics["tool_metrics"].items()
        ]
        
        tools.sort(key=lambda x: x[1], reverse=True)
        return tools[:limit]
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.metrics = self._create_empty_metrics()
        self._save_metrics()


# Global metrics collector
_global_collector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector"""
    return _global_collector


# Test the metrics collector
if __name__ == "__main__":
    print("=" * 60)
    print("METRICS COLLECTOR - TEST")
    print("=" * 60)
    
    collector = MetricsCollector(metrics_file="logs/test_metrics.json")
    
    # Record some agent calls
    print("\n1️⃣ Recording agent calls...")
    collector.record_agent_call("GoalAnalyzer", "analyze_goal", 1.5, True)
    collector.record_agent_call("GoalAnalyzer", "analyze_goal", 1.2, True)
    collector.record_agent_call("CurriculumDesigner", "design_curriculum", 3.5, True)
    collector.record_agent_call("ResourceFinder", "find_resources", 2.1, False, "API timeout")
    print("   ✅ Calls recorded")
    
    # Record tool usage
    print("\n2️⃣ Recording tool usage...")
    collector.record_tool_usage("difficulty_estimator", 0.05, True)
    collector.record_tool_usage("time_calculator", 0.03, True)
    collector.record_tool_usage("resource_scorer", 0.08, True)
    print("   ✅ Tool usage recorded")
    
    # Record system events
    print("\n3️⃣ Recording system events...")
    collector.record_learning_path_created()
    collector.record_study_session(2.5)
    print("   ✅ Events recorded")
    
    # Get summary
    print("\n4️⃣ Metrics summary:")
    summary = collector.get_summary()
    print(f"   Total Requests: {summary['system']['total_requests']}")
    print(f"   Success Rate: {summary['system']['success_rate']}%")
    print(f"   Avg Response Time: {summary['system']['avg_response_time']}s")
    print(f"   Learning Paths: {summary['system']['learning_paths_created']}")
    
    # Agent stats
    print("\n5️⃣ Agent statistics:")
    for agent, calls in summary['agents']['top_agents']:
        print(f"   {agent}: {calls} calls")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)