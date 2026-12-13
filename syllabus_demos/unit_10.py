"""
UNIT 10: Threads and Concurrency.
Demonstrates a Producer-Consumer workflow using a bounded shared buffer,
queue.Queue, and threading.Condition (wait / notify_all).
"""
from modules.concurrency_demo import run_producer_consumer_demo


def run_demo(custom_input: dict | None = None) -> dict:
    capacity = int((custom_input or {}).get("buffer_capacity", 3))
    num_consumers = int((custom_input or {}).get("num_consumers", 2))
    result = run_producer_consumer_demo(
        buffer_capacity=capacity,
        num_consumers=num_consumers,
    )

    return {
        "unit_number": 10,
        "title": "Threads and Concurrency (Producer-Consumer)",
        "concepts": [
            "Producer-Consumer concurrency pattern",
            "Bounded shared buffer capacity",
            "threading.Condition wait() and notify_all() synchronization",
            "Thread-safe queue.Queue result collection",
        ],
        "explanation": (
            "TaskProducer generates study tasks and places them into a capacity-limited shared buffer. "
            "Two consumer threads retrieve and process tasks concurrently. threading.Condition pauses "
            "the producer when the buffer is full and pauses consumers when empty."
        ),
        "used_in": "modules/concurrency_demo.py",
        "source_file": "modules/concurrency_demo.py",
        "line_explanations": [
            {"lines": "while len(shared_buffer) >= capacity: condition.wait()", "meaning": "Producer waits safely whenever the bounded buffer is full."},
            {"lines": "while len(shared_buffer) == 0: condition.wait()", "meaning": "Consumers wait safely whenever the buffer is empty."},
            {"lines": "condition.notify_all()", "meaning": "Wakes waiting threads after enqueueing or dequeueing a study task."},
        ],
        "sample_input": {
            "buffer_capacity": capacity,
            "num_consumers": num_consumers,
            "tasks_count": result["total_produced"],
        },
        "expected_output": f"All {result['total_produced']} tasks produced and processed with zero race conditions.",
        "actual_output": result,
        "success": result["total_produced"] == result["total_processed"],
    }
