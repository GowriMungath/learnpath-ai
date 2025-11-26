"""
Execution Tracer
----------------
Tracks execution flow through the multi-agent system.
Creates trace spans for monitoring agent interactions.
"""

import json
import os
import time
from datetime import datetime
from typing import Optional, Dict, Any
from contextlib import contextmanager


class Tracer:
    """
    Tracks execution flow and creates trace spans.
    """
    
    def __init__(self, trace_file: str = "logs/traces.json"):
        """
        Initialize the tracer.
        
        Args:
            trace_file (str): File to store traces
        """
        self.trace_file = trace_file
        self.current_trace_id = None
        self.spans = []
        self._ensure_logs_directory()
    
    def _ensure_logs_directory(self):
        """Create logs directory if needed"""
        logs_dir = os.path.dirname(self.trace_file)
        if logs_dir and not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
    
    def start_trace(self, trace_name: str, metadata: Dict = None) -> str:
        """
        Start a new trace.
        
        Args:
            trace_name (str): Name of the trace
            metadata (dict): Additional metadata
            
        Returns:
            str: Trace ID
        """
        trace_id = f"trace_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        self.current_trace_id = trace_id
        self.spans = []
        
        trace_data = {
            "trace_id": trace_id,
            "trace_name": trace_name,
            "start_time": datetime.now().isoformat(),
            "metadata": metadata or {},
            "spans": []
        }
        
        # Save initial trace
        self._save_trace(trace_data)
        
        return trace_id
    
    @contextmanager
    def span(self, span_name: str, span_type: str = "operation", metadata: Dict = None):
        """
        Create a trace span (context manager).
        
        Args:
            span_name (str): Name of the span
            span_type (str): Type (agent/tool/operation)
            metadata (dict): Additional metadata
            
        Usage:
            with tracer.span("goal_analysis", "agent"):
                # code here
        """
        span_id = f"span_{len(self.spans)}"
        span_data = {
            "span_id": span_id,
            "span_name": span_name,
            "span_type": span_type,
            "start_time": datetime.now().isoformat(),
            "start_timestamp": time.time(),
            "metadata": metadata or {},
            "status": "in_progress"
        }
        
        self.spans.append(span_data)
        
        try:
            yield span_data
            
            # Mark as success
            span_data["status"] = "success"
            
        except Exception as e:
            # Mark as error
            span_data["status"] = "error"
            span_data["error"] = str(e)
            raise
            
        finally:
            # Record end time and duration
            end_time = time.time()
            span_data["end_time"] = datetime.now().isoformat()
            span_data["end_timestamp"] = end_time
            span_data["duration_seconds"] = end_time - span_data["start_timestamp"]
            
            # Update trace file
            self._update_trace()
    
    def add_event(self, event_name: str, event_data: Any = None):
        """
        Add an event to the current span.
        
        Args:
            event_name (str): Event name
            event_data: Event data
        """
        if self.spans:
            current_span = self.spans[-1]
            
            if "events" not in current_span:
                current_span["events"] = []
            
            current_span["events"].append({
                "timestamp": datetime.now().isoformat(),
                "event": event_name,
                "data": event_data
            })
    
    def set_attribute(self, key: str, value: Any):
        """
        Set an attribute on the current span.
        
        Args:
            key (str): Attribute key
            value: Attribute value
        """
        if self.spans:
            current_span = self.spans[-1]
            
            if "attributes" not in current_span:
                current_span["attributes"] = {}
            
            current_span["attributes"][key] = value
    
    def end_trace(self, status: str = "success", metadata: Dict = None):
        """
        End the current trace.
        
        Args:
            status (str): Final status
            metadata (dict): Final metadata
        """
        if not self.current_trace_id:
            return
        
        trace_data = self._load_trace(self.current_trace_id)
        
        if trace_data:
            trace_data["end_time"] = datetime.now().isoformat()
            trace_data["status"] = status
            trace_data["spans"] = self.spans
            
            if metadata:
                trace_data["metadata"].update(metadata)
            
            # Calculate total duration
            if trace_data.get("start_time"):
                start = datetime.fromisoformat(trace_data["start_time"])
                end = datetime.fromisoformat(trace_data["end_time"])
                trace_data["total_duration_seconds"] = (end - start).total_seconds()
            
            self._save_trace(trace_data)
        
        self.current_trace_id = None
        self.spans = []
    
    def _save_trace(self, trace_data: Dict):
        """Save trace data to file"""
        try:
            # Load existing traces
            traces = []
            if os.path.exists(self.trace_file):
                with open(self.trace_file, 'r') as f:
                    traces = json.load(f)
            
            # Add or update trace
            trace_id = trace_data["trace_id"]
            existing = False
            
            for i, t in enumerate(traces):
                if t.get("trace_id") == trace_id:
                    traces[i] = trace_data
                    existing = True
                    break
            
            if not existing:
                traces.append(trace_data)
            
            # Keep only last 100 traces
            if len(traces) > 100:
                traces = traces[-100:]
            
            # Save
            with open(self.trace_file, 'w') as f:
                json.dump(traces, f, indent=2)
                
        except Exception as e:
            print(f"Error saving trace: {e}")
    
    def _update_trace(self):
        """Update current trace with latest spans"""
        if not self.current_trace_id:
            return
        
        trace_data = self._load_trace(self.current_trace_id)
        if trace_data:
            trace_data["spans"] = self.spans
            self._save_trace(trace_data)
    
    def _load_trace(self, trace_id: str) -> Optional[Dict]:
        """Load a specific trace"""
        try:
            if os.path.exists(self.trace_file):
                with open(self.trace_file, 'r') as f:
                    traces = json.load(f)
                
                for trace in traces:
                    if trace.get("trace_id") == trace_id:
                        return trace
        except Exception as e:
            print(f"Error loading trace: {e}")
        
        return None
    
    def get_trace(self, trace_id: str) -> Optional[Dict]:
        """
        Get a specific trace by ID.
        
        Args:
            trace_id (str): Trace ID
            
        Returns:
            dict: Trace data or None
        """
        return self._load_trace(trace_id)
    
    def list_traces(self, limit: int = 10) -> list:
        """
        List recent traces.
        
        Args:
            limit (int): Number of traces to return
            
        Returns:
            list: List of traces
        """
        try:
            if os.path.exists(self.trace_file):
                with open(self.trace_file, 'r') as f:
                    traces = json.load(f)
                
                # Return most recent
                return traces[-limit:]
        except Exception as e:
            print(f"Error listing traces: {e}")
        
        return []
    
    def get_trace_summary(self, trace_id: str) -> Optional[Dict]:
        """
        Get a summary of a trace.
        
        Args:
            trace_id (str): Trace ID
            
        Returns:
            dict: Trace summary
        """
        trace = self.get_trace(trace_id)
        
        if not trace:
            return None
        
        spans = trace.get("spans", [])
        
        return {
            "trace_id": trace_id,
            "trace_name": trace.get("trace_name"),
            "status": trace.get("status"),
            "start_time": trace.get("start_time"),
            "end_time": trace.get("end_time"),
            "duration_seconds": trace.get("total_duration_seconds"),
            "total_spans": len(spans),
            "agent_spans": len([s for s in spans if s.get("span_type") == "agent"]),
            "tool_spans": len([s for s in spans if s.get("span_type") == "tool"]),
            "errors": len([s for s in spans if s.get("status") == "error"])
        }


# Global tracer instance
_global_tracer = Tracer()


def get_tracer() -> Tracer:
    """Get the global tracer instance"""
    return _global_tracer


# Test the tracer
if __name__ == "__main__":
    print("=" * 60)
    print("EXECUTION TRACER - TEST")
    print("=" * 60)
    
    tracer = Tracer(trace_file="logs/test_traces.json")
    
    # Start a trace
    print("\n1️⃣ Starting trace...")
    trace_id = tracer.start_trace("test_workflow", {"user": "test_user"})
    print(f"   Trace ID: {trace_id}")
    
    # Create spans
    print("\n2️⃣ Creating spans...")
    
    with tracer.span("goal_analysis", "agent", {"agent": "GoalAnalyzer"}):
        time.sleep(0.1)
        tracer.add_event("goal_received", {"goal": "Learn Python"})
        tracer.set_attribute("skill", "Python")
        time.sleep(0.1)
    
    with tracer.span("curriculum_design", "agent", {"agent": "CurriculumDesigner"}):
        time.sleep(0.15)
        tracer.add_event("modules_created", {"count": 4})
    
    with tracer.span("difficulty_estimation", "tool"):
        time.sleep(0.05)
        tracer.set_attribute("difficulty", "medium")
    
    print("   ✅ Spans created")
    
    # End trace
    print("\n3️⃣ Ending trace...")
    tracer.end_trace("success", {"total_modules": 4})
    print("   ✅ Trace completed")
    
    # Get summary
    print("\n4️⃣ Trace summary:")
    summary = tracer.get_trace_summary(trace_id)
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    # List traces
    print("\n5️⃣ Recent traces:")
    traces = tracer.list_traces(5)
    for trace in traces:
        print(f"   - {trace.get('trace_id')}: {trace.get('trace_name')}")
    
    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)