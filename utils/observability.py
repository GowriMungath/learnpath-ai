import time
from utils.tracer import get_tracer
from utils.metrics import get_metrics_collector

tracer = get_tracer()
metrics = get_metrics_collector()


def trace_agent_call(agent_name: str, method_name: str):
    """
    Decorator to add tracing and metrics around agent methods.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            trace_id = tracer.start_trace(method_name)
            with tracer.span(method_name, "agent"):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    metrics.record_agent_call(agent_name, method_name, time.time() - start_time, success=True)
                    return result
                except Exception as e:
                    metrics.record_agent_call(agent_name, method_name, time.time() - start_time, success=False)
                    raise e
                finally:
                    tracer.end_trace("success")
        return wrapper
    return decorator
