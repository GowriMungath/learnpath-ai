"""
Metrics Dashboard
-----------------
Simple CLI dashboard for viewing system metrics, traces, and logs.
"""

import os
import json
from datetime import datetime
from utils.tracer import get_tracer
from utils.metrics import get_metrics_collector


class MetricsDashboard:
    """
    Interactive dashboard for viewing observability data.
    """
    
    def __init__(self):
        """Initialize the dashboard"""
        self.metrics = get_metrics_collector()   # singleton
        self.tracer = get_tracer()              # singleton
        self.running = True

    
    def start(self):
        """Start the dashboard"""
        while self.running:
            self.display_main_menu()
            choice = self.get_choice()
            self.handle_choice(choice)
    
    def display_main_menu(self):
        """Display main dashboard menu"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print(" " * 20 + "📊 METRICS DASHBOARD")
        print("=" * 70 + "\n")
        
        print("1. 📈 System Overview")
        print("2. 🤖 Agent Metrics")
        print("3. 🔧 Tool Metrics")
        print("4. 🔍 View Traces")
        print("5. 📊 Success Rates")
        print("6. ⏱️  Response Times")
        print("7. 📝 Recent Logs")
        print("8. 🔄 Refresh Data")
        print("9. 🚪 Exit")
        print("\n" + "-" * 70)
    
    def get_choice(self) -> str:
        """Get menu choice"""
        return input("\n👉 Enter choice (1-9): ").strip()
    
    def handle_choice(self, choice: str):
        """Handle menu selection"""
        if choice == '1':
            self.show_system_overview()
        elif choice == '2':
            self.show_agent_metrics()
        elif choice == '3':
            self.show_tool_metrics()
        elif choice == '4':
            self.show_traces()
        elif choice == '5':
            self.show_success_rates()
        elif choice == '6':
            self.show_response_times()
        elif choice == '7':
            self.show_recent_logs()
        elif choice == '8':
            self.refresh_data()
        elif choice == '9':
            self.running = False
        else:
            print("❌ Invalid choice")
            input("\nPress Enter to continue...")
    
    def clear_screen(self):
        """Clear screen"""
        print("\n" * 50)
    
    # View: System Overview
    
    def show_system_overview(self):
        """Display system overview"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("📈 SYSTEM OVERVIEW")
        print("=" * 70 + "\n")
        
        summary = self.metrics.get_summary()
        system = summary["system"]
        
        print("🔢 REQUEST STATISTICS")
        print("-" * 70)
        print(f"  Total Requests: {system['total_requests']}")
        print(f"  Success Rate: {system['success_rate']}%")
        print(f"  Avg Response Time: {system['avg_response_time']}s")
        
        print("\n📚 LEARNING METRICS")
        print("-" * 70)
        print(f"  Learning Paths Created: {system['learning_paths_created']}")
        print(f"  Study Sessions Logged: {system['study_sessions_logged']}")
        
        print("\n🤖 AGENT STATISTICS")
        print("-" * 70)
        print(f"  Total Agents: {summary['agents']['total_agents']}")
        print(f"  Top Agents:")
        for agent, calls in summary['agents']['top_agents']:
            print(f"    • {agent}: {calls} calls")
        
        print("\n🔧 TOOL STATISTICS")
        print("-" * 70)
        print(f"  Total Tools: {summary['tools']['total_tools']}")
        if summary['tools']['most_used']:
            print(f"  Most Used Tools:")
            for tool, uses in summary['tools']['most_used']:
                print(f"    • {tool}: {uses} uses")
        
        input("\n\nPress Enter to continue...")
    
    # View: Agent Metrics
    
    def show_agent_metrics(self):
        """Display detailed agent metrics"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("🤖 AGENT METRICS")
        print("=" * 70 + "\n")
        
        agent_metrics = self.metrics.metrics.get("agent_metrics", {})
        
        if not agent_metrics:
            print("No agent metrics available yet.")
            input("\n\nPress Enter to continue...")
            return
        
        for agent_name, metrics in agent_metrics.items():
            print(f"\n{agent_name}")
            print("-" * 70)
            print(f"  Total Calls: {metrics['total_calls']}")
            print(f"  Successful: {metrics['successful_calls']} ({self._calc_percentage(metrics['successful_calls'], metrics['total_calls'])}%)")
            print(f"  Failed: {metrics['failed_calls']} ({self._calc_percentage(metrics['failed_calls'], metrics['total_calls'])}%)")
            print(f"  Avg Time: {metrics['average_time_seconds']:.3f}s")
            
            # Show operations
            if metrics.get('operations'):
                print(f"\n  Operations:")
                for op_name, op_data in metrics['operations'].items():
                    success_rate = self._calc_percentage(op_data['success_count'], op_data['count'])
                    print(f"    • {op_name}: {op_data['count']} calls ({success_rate}% success)")
            
            # Show recent errors
            if metrics.get('errors'):
                print(f"\n  Recent Errors ({len(metrics['errors'])}):")
                for error in metrics['errors'][-3:]:  # Show last 3
                    print(f"    • {error['operation']}: {error['error'][:50]}")
        
        input("\n\nPress Enter to continue...")
    
    # View: Tool Metrics
    
    def show_tool_metrics(self):
        """Display tool metrics"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("🔧 TOOL METRICS")
        print("=" * 70 + "\n")
        
        tool_metrics = self.metrics.metrics.get("tool_metrics", {})
        
        if not tool_metrics:
            print("No tool metrics available yet.")
            input("\n\nPress Enter to continue...")
            return
        
        for tool_name, metrics in tool_metrics.items():
            print(f"\n{tool_name}")
            print("-" * 70)
            print(f"  Total Uses: {metrics['total_uses']}")
            print(f"  Successful: {metrics['successful_uses']} ({self._calc_percentage(metrics['successful_uses'], metrics['total_uses'])}%)")
            print(f"  Failed: {metrics['failed_uses']} ({self._calc_percentage(metrics['failed_uses'], metrics['total_uses'])}%)")
            print(f"  Avg Time: {metrics['average_time_seconds']:.3f}s")
        
        input("\n\nPress Enter to continue...")
    
    # View: Traces
    
    def show_traces(self):
        """Display recent traces"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("🔍 RECENT TRACES")
        print("=" * 70 + "\n")
        
        traces = self.tracer.list_traces(10)
        
        if not traces:
            print("No traces available yet.")
            input("\n\nPress Enter to continue...")
            return
        
        print(f"Showing last {len(traces)} traces:\n")
        
        for i, trace in enumerate(traces, 1):
            status_emoji = "✅" if trace.get('status') == 'success' else "❌"
            print(f"{i}. {status_emoji} {trace.get('trace_name')}")
            print(f"   ID: {trace.get('trace_id')}")
            print(f"   Time: {trace.get('start_time', 'N/A')[:19]}")
            
            if trace.get('total_duration_seconds'):
                print(f"   Duration: {trace['total_duration_seconds']:.2f}s")
            
            spans = trace.get('spans', [])
            print(f"   Spans: {len(spans)}")
            print()
        
        # Option to view details
        if input("\nView trace details? (y/n): ").lower() == 'y':
            try:
                choice = int(input("Enter trace number: "))
                if 1 <= choice <= len(traces):
                    self._show_trace_details(traces[choice - 1])
            except ValueError:
                pass
        
        input("\n\nPress Enter to continue...")
    
    def _show_trace_details(self, trace: dict):
        """Show detailed trace information"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print(f"🔍 TRACE DETAILS: {trace.get('trace_name')}")
        print("=" * 70 + "\n")
        
        print(f"Trace ID: {trace.get('trace_id')}")
        print(f"Status: {trace.get('status')}")
        print(f"Duration: {trace.get('total_duration_seconds', 0):.2f}s")
        print(f"Start: {trace.get('start_time', 'N/A')[:19]}")
        print(f"End: {trace.get('end_time', 'N/A')[:19]}")
        
        print("\n📊 SPANS:")
        print("-" * 70)
        
        for span in trace.get('spans', []):
            status = "✅" if span.get('status') == 'success' else "❌"
            print(f"\n{status} {span.get('span_name')} ({span.get('span_type')})")
            print(f"  Duration: {span.get('duration_seconds', 0):.3f}s")
            
            if span.get('attributes'):
                print(f"  Attributes: {span['attributes']}")
            
            if span.get('events'):
                print(f"  Events: {len(span['events'])}")
                for event in span['events']:
                    print(f"    • {event.get('event')}")
        
        input("\n\nPress Enter to continue...")
    
    # View: Success Rates
    
    def show_success_rates(self):
        """Display success rates"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("📊 SUCCESS RATES")
        print("=" * 70 + "\n")
        
        # Overall success rate
        overall_rate = self.metrics.get_success_rate()
        print(f"Overall Success Rate: {overall_rate:.2f}%")
        print(self._create_progress_bar(overall_rate))
        
        # Agent success rates
        print("\n🤖 AGENT SUCCESS RATES")
        print("-" * 70)
        
        agent_rates = self.metrics.get_agent_success_rates()
        
        for agent_name, rate in sorted(agent_rates.items(), key=lambda x: x[1], reverse=True):
            print(f"\n{agent_name}: {rate:.2f}%")
            print(self._create_progress_bar(rate))
        
        input("\n\nPress Enter to continue...")
    
    # View: Response Times
    
    def show_response_times(self):
        """Display response times"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("⏱️  RESPONSE TIMES")
        print("=" * 70 + "\n")
        
        # Overall average
        avg_time = self.metrics.get_average_response_time()
        print(f"Overall Average: {avg_time:.3f}s\n")
        
        # Agent response times
        print("🤖 AGENT RESPONSE TIMES")
        print("-" * 70)
        
        slowest = self.metrics.get_slowest_agents(10)
        
        for agent_name, avg_time in slowest:
            print(f"  {agent_name}: {avg_time:.3f}s")
        
        input("\n\nPress Enter to continue...")
    
    # View: Recent Logs
    
    def show_recent_logs(self):
        """Display recent log entries"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("📝 RECENT LOGS")
        print("=" * 70 + "\n")
        
        # Find today's log file
        log_file = f"logs/learnpath_{datetime.now().strftime('%Y%m%d')}.log"
        
        if not os.path.exists(log_file):
            print("No logs available for today.")
            input("\n\nPress Enter to continue...")
            return
        
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
            
            # Show last 20 lines
            print(f"Showing last 20 log entries:\n")
            for line in lines[-20:]:
                print(line.rstrip())
        
        except Exception as e:
            print(f"Error reading logs: {e}")
        
        input("\n\nPress Enter to continue...")
    
    # Utilities
    
    def refresh_data(self):
        print("\n♻️  Refreshing data...")
        self.metrics = get_metrics_collector()
        self.tracer = get_tracer()
        print("✅ Data refreshed!")
        input("\nPress Enter to continue...")

    
    def _calc_percentage(self, part: int, total: int) -> float:
        """Calculate percentage"""
        if total == 0:
            return 0.0
        return round((part / total) * 100, 2)
    
    def _create_progress_bar(self, percentage: float, width: int = 50) -> str:
        """Create a text progress bar"""
        filled = int(width * percentage / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"[{bar}] {percentage:.1f}%"


# Main entry point
def main():
    """Run the metrics dashboard"""
    try:
        dashboard = MetricsDashboard()
        dashboard.start()
        print("\n👋 Goodbye!\n")
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()