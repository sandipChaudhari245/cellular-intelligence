"""
Organ Layer - Coordinates multiple Tissue Layers to provide a subsystem function.

Analogous to biological organs that combine different tissue types
to perform complex functions (e.g., the heart combines muscle tissue,
nerve tissue, and connective tissue).
"""

import logging
from typing import Dict, List
from .tissue_layer import TissueLayer

logger = logging.getLogger(__name__)


class OrganLayer:
    """
    Coordinates multiple tissue layers to provide a functional subsystem.
    Handles cross-tissue communication, routing, and health aggregation.
    """

    def __init__(self, organ_id: str, organ_function: str = "processing"):
        self.organ_id = organ_id
        self.organ_function = organ_function
        self.tissues: Dict[str, TissueLayer] = {}
        self._routing_table: Dict[str, str] = {}  # task_type -> tissue_id

    def add_tissue(self, tissue: TissueLayer, task_types: List[str] = None):
        """Add a tissue layer and register its task routing."""
        self.tissues[tissue.tissue_id] = tissue
        if task_types:
            for tt in task_types:
                self._routing_table[tt] = tissue.tissue_id

    def process_task(self, task: Dict) -> Dict:
        """Route task to the appropriate tissue based on task type."""
        task_type = task.get("type", "compute")
        tissue_id = self._routing_table.get(task_type)

        if tissue_id and tissue_id in self.tissues:
            return self.tissues[tissue_id].route_task(task)

        # Default: route to tissue with lowest load
        if self.tissues:
            best_tissue = min(self.tissues.values(),
                            key=lambda t: t._tasks_routed)
            return best_tissue.route_task(task)

        return {"status": "organ_failure", "organ_id": self.organ_id,
                "reason": "no_tissues"}

    def health_check(self) -> Dict:
        """Aggregate health from all tissues."""
        tissue_reports = {}
        for tid, tissue in self.tissues.items():
            tissue_reports[tid] = tissue.health_check()

        total_cells = sum(r["total_cells"] for r in tissue_reports.values())
        total_healthy = sum(r["healthy"] for r in tissue_reports.values())
        organ_health = total_healthy / total_cells if total_cells > 0 else 0

        return {
            "organ_id": self.organ_id,
            "function": self.organ_function,
            "organ_health": round(organ_health, 3),
            "total_cells": total_cells,
            "healthy_cells": total_healthy,
            "tissues": tissue_reports
        }

    def inject_fault(self, tissue_id: str = None, num_cells: int = 1):
        """Inject faults into specific or random tissue."""
        if tissue_id and tissue_id in self.tissues:
            self.tissues[tissue_id].inject_fault(num_cells)
        elif self.tissues:
            import random
            tissue = random.choice(list(self.tissues.values()))
            tissue.inject_fault(num_cells)

    def get_aggregate_metrics(self) -> Dict:
        metrics = {}
        total_processed = 0
        total_failed = 0
        for tid, tissue in self.tissues.items():
            tm = tissue.get_aggregate_metrics()
            metrics[tid] = tm
            total_processed += tm["tasks_processed"]
            total_failed += tm["tasks_failed"]

        return {
            "organ_id": self.organ_id,
            "total_tasks_processed": total_processed,
            "total_tasks_failed": total_failed,
            "overall_success_rate": total_processed / (total_processed + total_failed) if (total_processed + total_failed) > 0 else 1.0,
            "tissue_metrics": metrics
        }

    def __repr__(self):
        return f"OrganLayer(id={self.organ_id}, function={self.organ_function}, tissues={len(self.tissues)})"
