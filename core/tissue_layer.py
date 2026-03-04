"""
Tissue Layer - Manages a group of homogeneous Cell Agents.

Inspired by biological tissues where similar cells work together
to perform a specific function. The tissue layer handles:
- Local load balancing across cells
- Health monitoring of constituent cells
- Triggering cell replacement (division) when cells fail
- Aggregating metrics for organ-level reporting
"""

import logging
import random
from typing import Dict, List, Optional
from .cell_agent import CellAgent, CellState

logger = logging.getLogger(__name__)


class TissueLayer:
    """
    Manages a cluster of similar cell agents, providing local
    coordination analogous to biological tissue.
    """

    def __init__(self, tissue_id: str, cell_type: str, num_cells: int = 10,
                 processing_capacity: float = 1.0, failure_rate: float = 0.01,
                 redundancy_factor: int = 2):
        self.tissue_id = tissue_id
        self.cell_type = cell_type
        self.redundancy_factor = redundancy_factor
        self.min_healthy_cells = max(1, num_cells // 2)
        self.target_cell_count = num_cells

        # Initialize cells
        self.cells: List[CellAgent] = []
        for i in range(num_cells):
            cell = CellAgent(
                cell_id=f"{tissue_id}-cell-{i:03d}",
                cell_type=cell_type,
                processing_capacity=processing_capacity,
                failure_rate=failure_rate
            )
            self.cells.append(cell)

        # Connect neighbors (ring topology + random shortcuts)
        self._build_neighborhood()

        self._tasks_routed = 0
        self._tasks_rerouted = 0

    def _build_neighborhood(self):
        """Create cell neighborhood connections (small-world network)."""
        n = len(self.cells)
        for i, cell in enumerate(self.cells):
            cell.neighbors = []
            # Ring neighbors
            for offset in [-1, 1]:
                neighbor_idx = (i + offset) % n
                if self.cells[neighbor_idx] not in cell.neighbors:
                    cell.neighbors.append(self.cells[neighbor_idx])
            # Random shortcut (small-world property)
            if n > 4:
                shortcut = random.randint(0, n - 1)
                if shortcut != i and self.cells[shortcut] not in cell.neighbors:
                    cell.neighbors.append(self.cells[shortcut])

    def route_task(self, task: Dict) -> Dict:
        """Route a task to the healthiest available cell (load balancing)."""
        self._tasks_routed += 1
        healthy_cells = [c for c in self.cells if c.state in (CellState.HEALTHY, CellState.STRESSED)]

        if not healthy_cells:
            # Emergency: try recovering cells
            recovering = [c for c in self.cells if c.state == CellState.RECOVERING]
            if recovering:
                healthy_cells = recovering
            else:
                return {"status": "tissue_failure", "tissue_id": self.tissue_id,
                        "reason": "no_available_cells"}

        # Select cell with lowest load and highest health
        selected = min(healthy_cells, key=lambda c: (c._load, -c.metrics.health_score))
        result = selected.process_task(task)

        # If failed, reroute to another cell
        if result.get("status") == "failed" and len(healthy_cells) > 1:
            self._tasks_rerouted += 1
            backup = [c for c in healthy_cells if c.cell_id != selected.cell_id]
            if backup:
                fallback = min(backup, key=lambda c: c._load)
                result = fallback.process_task(task)

        return result

    def health_check(self) -> Dict:
        """Perform health assessment across all cells."""
        states = {}
        for cell in self.cells:
            state = cell.check_health()
            states[cell.cell_id] = state

        healthy = sum(1 for s in states.values() if s == CellState.HEALTHY)
        stressed = sum(1 for s in states.values() if s == CellState.STRESSED)
        failing = sum(1 for s in states.values() if s == CellState.FAILING)
        dead = sum(1 for s in states.values() if s == CellState.DEAD)

        # Trigger repairs for failing cells
        for cell in self.cells:
            if cell.state == CellState.FAILING:
                cell.attempt_recovery()

        # Replace dead cells (cell division)
        self._replace_dead_cells()

        return {
            "tissue_id": self.tissue_id,
            "total_cells": len(self.cells),
            "healthy": healthy,
            "stressed": stressed,
            "failing": failing,
            "dead": dead,
            "tissue_health": healthy / len(self.cells) if self.cells else 0,
            "tasks_routed": self._tasks_routed,
            "tasks_rerouted": self._tasks_rerouted
        }

    def _replace_dead_cells(self):
        """Replace dead cells through cell division (self-repair)."""
        dead_cells = [c for c in self.cells if c.state == CellState.DEAD]
        healthy_cells = [c for c in self.cells if c.state == CellState.HEALTHY]

        for dead_cell in dead_cells:
            if healthy_cells:
                # Healthy cell divides to replace dead one
                parent = random.choice(healthy_cells)
                new_cell = CellAgent(
                    cell_id=dead_cell.cell_id + "-r",
                    cell_type=self.cell_type,
                    processing_capacity=parent.processing_capacity,
                    failure_rate=parent.failure_rate
                )
                idx = self.cells.index(dead_cell)
                self.cells[idx] = new_cell
                logger.info(f"Tissue {self.tissue_id}: Replaced {dead_cell.cell_id} with {new_cell.cell_id}")
                self._build_neighborhood()

    def inject_fault(self, num_cells: int = 1):
        """Simulate faults by killing random cells."""
        alive = [c for c in self.cells if c.state != CellState.DEAD]
        targets = random.sample(alive, min(num_cells, len(alive)))
        for cell in targets:
            cell.state = CellState.DEAD
            cell.metrics.health_score = 0.0
            logger.info(f"FAULT INJECTED: Cell {cell.cell_id} killed")

    def get_aggregate_metrics(self) -> Dict:
        total_processed = sum(c.metrics.tasks_processed for c in self.cells)
        total_failed = sum(c.metrics.tasks_failed for c in self.cells)
        avg_health = sum(c.metrics.health_score for c in self.cells) / len(self.cells) if self.cells else 0
        all_times = []
        for c in self.cells:
            all_times.extend(c.metrics.response_times)
        avg_rt = sum(all_times) / len(all_times) if all_times else 0

        return {
            "tissue_id": self.tissue_id,
            "cells": len(self.cells),
            "tasks_processed": total_processed,
            "tasks_failed": total_failed,
            "success_rate": total_processed / (total_processed + total_failed) if (total_processed + total_failed) > 0 else 1.0,
            "avg_health": round(avg_health, 3),
            "avg_response_time": round(avg_rt, 6),
            "reroute_rate": self._tasks_rerouted / self._tasks_routed if self._tasks_routed > 0 else 0
        }

    def __repr__(self):
        alive = sum(1 for c in self.cells if c.state != CellState.DEAD)
        return f"TissueLayer(id={self.tissue_id}, cells={alive}/{len(self.cells)}, type={self.cell_type})"
