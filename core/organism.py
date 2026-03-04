"""
Organism Layer - The top-level coordinator of the Cellular Intelligence system.

Represents the entire multi-agent system as a biological organism,
coordinating organ subsystems, managing system-wide health, and
orchestrating the immune response.
"""

import time
import logging
from typing import Dict, List, Optional
from .organ_layer import OrganLayer
from .tissue_layer import TissueLayer
from .cell_agent import CellAgent, CellState

logger = logging.getLogger(__name__)


class Organism:
    """
    Top-level system coordinator - the complete Cellular Intelligence system.

    Manages:
    - Multiple organ subsystems
    - System-wide health monitoring (nervous system analog)
    - Immune response coordination
    - Global task routing
    - System-wide metrics and reporting
    """

    def __init__(self, name: str = "CellularIntelligence"):
        self.name = name
        self.organs: Dict[str, OrganLayer] = {}
        self._created_at = time.time()
        self._total_tasks = 0
        self._total_successes = 0
        self._total_failures = 0
        self._fault_events = []
        self._repair_events = []
        self._health_history = []

    def add_organ(self, organ: OrganLayer):
        """Register an organ subsystem."""
        self.organs[organ.organ_id] = organ

    def process_task(self, task: Dict) -> Dict:
        """Route task to the appropriate organ."""
        self._total_tasks += 1
        organ_id = task.get("organ", None)

        if organ_id and organ_id in self.organs:
            result = self.organs[organ_id].process_task(task)
        elif self.organs:
            # Round-robin or least-loaded routing
            best_organ = min(self.organs.values(),
                           key=lambda o: sum(t._tasks_routed for t in o.tissues.values()))
            result = best_organ.process_task(task)
        else:
            result = {"status": "system_failure", "reason": "no_organs"}

        if result.get("status") == "success":
            self._total_successes += 1
        else:
            self._total_failures += 1

        return result

    def process_batch(self, tasks: List[Dict]) -> List[Dict]:
        """Process a batch of tasks."""
        return [self.process_task(task) for task in tasks]

    def system_health_check(self) -> Dict:
        """Comprehensive system health check (nervous system function)."""
        organ_reports = {}
        total_cells = 0
        healthy_cells = 0

        for oid, organ in self.organs.items():
            report = organ.health_check()
            organ_reports[oid] = report
            total_cells += report["total_cells"]
            healthy_cells += report["healthy_cells"]

        system_health = healthy_cells / total_cells if total_cells > 0 else 0
        self._health_history.append({
            "timestamp": time.time(),
            "health": system_health,
            "total_cells": total_cells,
            "healthy_cells": healthy_cells
        })

        return {
            "organism": self.name,
            "system_health": round(system_health, 3),
            "total_cells": total_cells,
            "healthy_cells": healthy_cells,
            "uptime": time.time() - self._created_at,
            "total_tasks": self._total_tasks,
            "success_rate": self._total_successes / self._total_tasks if self._total_tasks > 0 else 1.0,
            "organs": organ_reports,
            "fault_events": len(self._fault_events),
            "repair_events": len(self._repair_events)
        }

    def inject_fault(self, organ_id: str = None, severity: int = 1):
        """Inject faults for testing resilience."""
        event = {"timestamp": time.time(), "organ": organ_id, "severity": severity}
        self._fault_events.append(event)

        if organ_id and organ_id in self.organs:
            self.organs[organ_id].inject_fault(num_cells=severity)
        elif self.organs:
            import random
            organ = random.choice(list(self.organs.values()))
            organ.inject_fault(num_cells=severity)

    def get_all_cells(self) -> List[CellAgent]:
        """Get flat list of all cells in the system."""
        cells = []
        for organ in self.organs.values():
            for tissue in organ.tissues.values():
                cells.extend(tissue.cells)
        return cells

    def get_system_metrics(self) -> Dict:
        all_cells = self.get_all_cells()
        alive = sum(1 for c in all_cells if c.state != CellState.DEAD)
        healthy = sum(1 for c in all_cells if c.state == CellState.HEALTHY)
        total_processed = sum(c.metrics.tasks_processed for c in all_cells)
        total_failed = sum(c.metrics.tasks_failed for c in all_cells)
        total_recoveries = sum(c.metrics.recoveries for c in all_cells)

        return {
            "organism": self.name,
            "total_cells": len(all_cells),
            "alive_cells": alive,
            "healthy_cells": healthy,
            "total_tasks_processed": total_processed,
            "total_tasks_failed": total_failed,
            "system_success_rate": total_processed / (total_processed + total_failed) if (total_processed + total_failed) > 0 else 1.0,
            "total_recoveries": total_recoveries,
            "fault_events": len(self._fault_events),
            "health_history": self._health_history
        }

    @staticmethod
    def build_standard_system(cells_per_tissue: int = 10, tissues_per_organ: int = 3,
                               num_organs: int = 3, failure_rate: float = 0.01) -> 'Organism':
        """Factory method to build a standard hierarchical system."""
        org = Organism(name=f"CI-System-{cells_per_tissue*tissues_per_organ*num_organs}cells")

        organ_configs = [
            ("compute-organ", "computation", ["compute", "analyze"]),
            ("memory-organ", "storage", ["store", "retrieve"]),
            ("io-organ", "communication", ["input", "output"]),
        ]

        for i in range(num_organs):
            if i < len(organ_configs):
                oid, func, task_types = organ_configs[i]
            else:
                oid, func, task_types = f"organ-{i}", "general", ["compute"]

            organ = OrganLayer(organ_id=oid, organ_function=func)

            for j in range(tissues_per_organ):
                tissue = TissueLayer(
                    tissue_id=f"{oid}-tissue-{j:02d}",
                    cell_type=func,
                    num_cells=cells_per_tissue,
                    failure_rate=failure_rate
                )
                organ.add_tissue(tissue, task_types if j == 0 else None)

            org.add_organ(organ)

        total = cells_per_tissue * tissues_per_organ * num_organs
        logger.info(f"Built system: {num_organs} organs, {num_organs*tissues_per_organ} tissues, {total} cells")
        return org

    def __repr__(self):
        total_cells = len(self.get_all_cells())
        return f"Organism(name={self.name}, organs={len(self.organs)}, total_cells={total_cells})"
