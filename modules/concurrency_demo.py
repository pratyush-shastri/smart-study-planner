"""
Threads and Concurrency module (Unit 10).
Implements a Producer-Consumer pipeline using a bounded shared buffer,
queue/list resource, and threading.Condition for wait/notify synchronization.
"""
import queue
import threading
import time
from datetime import datetime


def run_producer_consumer_demo(
    tasks_to_produce: list[str] | None = None,
    buffer_capacity: int = 3,
    num_consumers: int = 2,
) -> dict:
    """
    Demonstrate Producer-Consumer concurrency with bounded queue capacity,
    threading.Condition wait when full/empty, and thread-safe logs.
    """
    tasks = tasks_to_produce or [
        "Revise Mathematics Integration",
        "Finish Python Lab Record",
        "Practice DBMS Normalization",
        "Solve Physics Numericals",
        "Review Mechanics Free-Body Diagrams",
        "Prepare APP Viva Questions",
    ]
    capacity = max(1, int(buffer_capacity))
    shared_buffer: list[str] = []
    processed_queue: queue.Queue = queue.Queue()
    condition = threading.Condition()
    logs: list[str] = []
    sentinel = None

    def add_log(msg: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        logs.append(f"[{stamp}] {msg}")

    def producer() -> None:
        for idx, task in enumerate(tasks, start=1):
            with condition:
                while len(shared_buffer) >= capacity:
                    add_log(
                        f"Producer [{threading.current_thread().name}]: Queue FULL ({len(shared_buffer)}/{capacity}) — waiting..."
                    )
                    condition.wait()
                shared_buffer.append(task)
                add_log(
                    f"Producer [{threading.current_thread().name}]: Enqueued #{idx} '{task}' | Buffer={len(shared_buffer)}/{capacity}"
                )
                condition.notify_all()
            time.sleep(0.02)

        # Send sentinel for each consumer so they exit cleanly
        for _ in range(num_consumers):
            with condition:
                while len(shared_buffer) >= capacity:
                    condition.wait()
                shared_buffer.append(sentinel)
                condition.notify_all()

    def consumer(consumer_id: int) -> None:
        name = f"Consumer-{consumer_id}"
        while True:
            with condition:
                while len(shared_buffer) == 0:
                    add_log(f"{name}: Queue EMPTY (0/{capacity}) — waiting...")
                    condition.wait()
                item = shared_buffer.pop(0)
                if item is sentinel:
                    add_log(f"{name}: Received stop signal. Exiting cleanly.")
                    condition.notify_all()
                    break
                add_log(
                    f"{name}: Dequeued '{item}' | Buffer={len(shared_buffer)}/{capacity}"
                )
                condition.notify_all()
            time.sleep(0.03)
            processed_queue.put({"consumer": name, "task": item, "status": "Processed"})

    prod_thread = threading.Thread(target=producer, name="TaskProducer")
    cons_threads = [
        threading.Thread(target=consumer, args=(i + 1,), name=f"TaskConsumer-{i + 1}")
        for i in range(num_consumers)
    ]

    prod_thread.start()
    for c in cons_threads:
        c.start()

    prod_thread.join()
    for c in cons_threads:
        c.join()

    processed_items = []
    while not processed_queue.empty():
        processed_items.append(processed_queue.get())

    return {
        "buffer_capacity": capacity,
        "total_produced": len(tasks),
        "total_processed": len(processed_items),
        "processed_items": processed_items,
        "execution_logs": logs,
    }
