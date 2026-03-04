"""
Cell Agent - The fundamental computational unit in the Cellular Intelligence framework.

Each cell agent is an autonomous unit capable of:
- Processing tasks independently
- Communicating with neighboring cells
- Self-monitoring health and performance
- Triggering repair signals when degraded

Inspired by biological cells that maintain homeostasis while contributing to larger tissue functions.
"""

import uuid
import time
import random
import logging
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any

logger = logging.getLogger(__name__)


class CellState(Enum):
    HEALTHY = "healthy"
    STRESSED = "stressed"
    FAILING = "failing"
    DEAD = "dead"
    RECOVERING = "recovering"
    DIVIDING = "dividing"  # Creating a replacement


@dataclass
class CellMetrics:
    tasks_processed: int = 0
    tasks_failed: int = 0
    avg_response_time: float = 0.0
    health_score: float = 1.0
    uptime: float = 0.0
    messages_sent: int = 0
    messages_received: int = 0
    recoveries: int = 0
    response_times: list = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        total = self.tasks_processed + self.tasks_failed
        return self.tasks_processed / total if total > 0 else 1.0

    @property
    def p95_response_time(self) -> float:
        if not self.response_times:
            return 0.0
        sorted_times = sorted(self.response_times)
        idx = int(len(sorted_times) * 0.95)
        return sorted_times[min(idx, len(sorted_times) - 1)]


class CellAgent:
    """
    Fundamental autonomous agent unit inspired by biological cells.
    
    Properties:
    - Autonomy: Can process tasks independently
    - Communication: Sends/receives signals to/from neighbors
    - Self-monitoring: Tracks own health metrics
    - Apoptosis: Can gracefully shut down when irreparably damaged
    - Division: Can spawn replacement cells
    """

    def __init__(self, cell_id: str = None, cell_type: str = "generic",
                 processing_capacity: float = 1.0, failure_rate: float = 0.01):
        self.cell_id = cell_id or f"cell-{uuid.uuid4().hex[:8]}"
        self.cell_type = cell_type
        self.state = CellState.HEALTHY
        self.processing_capacity = processing_capacity
        self.failure_rate = failure_rate
        self.metrics = CellMetrics()
        self.neighbors: List['CellAgent'] = []
        self.message_queue: List[Dict] = []
        self.task_queue: List[Dict] = []
        self._created_at = time.time()
        self._stress_threshold = 0.6
        self._failure_threshold = 0.3
        self._task_handlers: Dict[str, Callable] = {}
        self._load = 0.0

        # Register default handlers
        self.register_handler("compute", self._handle_compute)
        self.register_handler("health_check", self._handle_health_check)
        self.register_handler("replicate", self._handle_replicate)

    def register_handler(self, task_type: str, handler: Callable):
        self._task_handlers[task_type] = handler

    def process_task(self, task: Dict) -> Dict:
        """Process a single task, updating metrics and health."""
        if self.state == CellState.DEAD:
            return {"status": "rejected", "reason": "cell_dead", "cell_id": self.cell_id}

        start_time = time.time()
        self._load = min(1.0, self._load + 0.1)

        # Simulate potential failure based on health and failure rate
        effective_failure_rate = self.failure_rate * (2.0 - self.metrics.health_score)
        if random.random() < effective_failure_rate:
            self.metrics.tasks_failed += 1
            self._degrade_health(0.15)
            elapsed = time.time() - start_time
            self.metrics.response_times.append(elapsed)
            return {"status": "failed", "reason": "processing_error", "cell_id": self.cell_id}

        # Route to appropriate handler
        task_type = task.get("type", "compute")
        handler = self._task_handlers.get(task_type, self._handle_compute)

        try:
            result = handler(task)
            elapsed = time.time() - start_time

            # Simulate processing time based on complexity
            complexity = task.get("complexity", 1.0)
            simulated_time = complexity * (0.01 / self.processing_capacity)
            elapsed = max(elapsed, simulated_time)

            self.metrics.tasks_processed += 1
            self.metrics.response_times.append(elapsed)
            self._update_avg_response_time(elapsed)
            self._load = max(0.0, self._load - 0.05)

            return {
                "status": "success",
                "result": result,
                "cell_id": self.cell_id,
                "processing_time": elapsed
            }
        except Exception as e:
            self.metrics.tasks_failed += 1
            self._degrade_health(0.1)
            logger.warning(f"Cell {self.cell_id} task error: {e}")
            return {"status": "error", "reason": str(e), "cell_id": self.cell_id}

    def _handle_compute(self, task: Dict) -> Any:
        """Default compute handler - simulates work."""
        complexity = task.get("complexity", 1.0)
        data = task.get("data", 0)
        # Simulate computation
        result = sum(range(int(complexity * 100))) + (data if isinstance(data, (int, float)) else 0)
        return {"computed": result, "complexity": complexity}

    def _handle_health_check(self, task: Dict) -> Dict:
        return self.get_health_report()

    def _handle_replicate(self, task: Dict) -> 'CellAgent':
        """Cell division - create a copy of this cell."""
        self.state = CellState.DIVIDING
        new_cell = CellAgent(
            cell_type=self.cell_type,
            processing_capacity=self.processing_capacity,
            failure_rate=self.failure_rate
        )
        self.state = CellState.HEALTHY
        return new_cell

    def receive_message(self, message: Dict):
        """Receive a message from another cell or layer."""
        self.message_queue.append(message)
        self.metrics.messages_received += 1

    def send_signal(self, signal_type: str, data: Dict = None):
        """Broadcast a signal to all neighbors (like cytokine signaling)."""
        message = {
            "from": self.cell_id,
            "signal": signal_type,
            "data": data or {},
            "timestamp": time.time()
        }
        for neighbor in self.neighbors:
            if neighbor.state != CellState.DEAD:
                neighbor.receive_message(message)
                self.metrics.messages_sent += 1

    def check_health(self) -> CellState:
        """Self-diagnostic check inspired by cellular homeostasis."""
        # Update health based on recent performance
        if self.metrics.success_rate < 0.5:
            self._degrade_health(0.2)
        elif self.metrics.success_rate > 0.9:
            self._improve_health(0.05)

        # Update state based on health score
        if self.metrics.health_score <= 0:
            self.state = CellState.DEAD
            self.send_signal("apoptosis", {"cell_id": self.cell_id})
        elif self.metrics.health_score < self._failure_threshold:
            self.state = CellState.FAILING
            self.send_signal("distress", {"cell_id": self.cell_id, "health": self.metrics.health_score})
        elif self.metrics.health_score < self._stress_threshold:
            self.state = CellState.STRESSED
            self.send_signal("stress", {"cell_id": self.cell_id, "health": self.metrics.health_score})
        elif self.state in (CellState.STRESSED, CellState.RECOVERING):
            self.state = CellState.HEALTHY

        self.metrics.uptime = time.time() - self._created_at
        return self.state

    def attempt_recovery(self) -> bool:
        """Attempt self-repair when in stressed/failing state."""
        if self.state == CellState.DEAD:
            return False

        self.state = CellState.RECOVERING
        # Reset partial state
        self.message_queue.clear()
        self._load = 0.0
        self._improve_health(0.3)
        self.metrics.recoveries += 1

        if self.metrics.health_score > self._stress_threshold:
            self.state = CellState.HEALTHY
            logger.info(f"Cell {self.cell_id} recovered successfully")
            return True

        logger.warning(f"Cell {self.cell_id} partial recovery, health: {self.metrics.health_score:.2f}")
        return False

    def get_health_report(self) -> Dict:
        return {
            "cell_id": self.cell_id,
            "state": self.state.value,
            "health_score": round(self.metrics.health_score, 3),
            "success_rate": round(self.metrics.success_rate, 3),
            "tasks_processed": self.metrics.tasks_processed,
            "tasks_failed": self.metrics.tasks_failed,
            "avg_response_time": round(self.metrics.avg_response_time, 6),
            "p95_response_time": round(self.metrics.p95_response_time, 6),
            "load": round(self._load, 3),
            "recoveries": self.metrics.recoveries
        }

    def _degrade_health(self, amount: float):
        self.metrics.health_score = max(0.0, self.metrics.health_score - amount)

    def _improve_health(self, amount: float):
        self.metrics.health_score = min(1.0, self.metrics.health_score + amount)

    def _update_avg_response_time(self, new_time: float):
        n = self.metrics.tasks_processed
        if n <= 1:
            self.metrics.avg_response_time = new_time
        else:
            self.metrics.avg_response_time = (
                self.metrics.avg_response_time * (n - 1) + new_time
            ) / n

    def __repr__(self):
        return f"CellAgent(id={self.cell_id}, type={self.cell_type}, state={self.state.value}, health={self.metrics.health_score:.2f})"
