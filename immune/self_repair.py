"""
Immune System - Bio-inspired self-repair and fault detection.

Implements the three-stage immune response from the paper:
1. Innate Immunity: Automatic, fast response to common failures
2. Adaptive Immunity: Learning from past failures to prevent recurrence
3. Memory Response: Quick response to previously seen failure patterns

Also implements:
- Patrol agents (analogous to white blood cells)
- Anomaly detection
- Automated cell replacement
"""

import time
import logging
import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from ..core.cell_agent import CellAgent, CellState
from ..core.organism import Organism

logger = logging.getLogger(__name__)


@dataclass
class ThreatSignature:
    """Represents a known failure pattern (adaptive immunity memory)."""
    signature_id: str
    pattern: str  # e.g., "rapid_degradation", "cascade_failure"
    first_seen: float = field(default_factory=time.time)
    occurrences: int = 1
    response_strategy: str = "isolate_and_replace"
    avg_recovery_time: float = 0.0


class ImmuneSystem:
    """
    Self-repair system inspired by biological immune response.
    
    Monitors the organism for failures, categorizes threats,
    and orchestrates repair responses.
    """

    def __init__(self, organism: Organism):
        self.organism = organism
        self.threat_memory: Dict[str, ThreatSignature] = {}
        self.patrol_interval = 0.1  # seconds between patrols
        self.repair_log: List[Dict] = []
        self.detection_count = 0
        self.repair_count = 0
        self.false_positives = 0
        self._cascade_detected = 0

        # Thresholds
        self.health_warning_threshold = 0.6
        self.health_critical_threshold = 0.3
        self.cascade_threshold = 0.3  # % of cells failing triggers cascade response

    def patrol(self) -> Dict:
        """
        Patrol the system checking all cells (like white blood cell patrol).
        Returns a health report with any actions taken.
        """
        actions = []
        all_cells = self.organism.get_all_cells()
        total = len(all_cells)
        
        failing_cells = []
        dead_cells = []
        stressed_cells = []

        for cell in all_cells:
            state = cell.check_health()
            if state == CellState.DEAD:
                dead_cells.append(cell)
            elif state == CellState.FAILING:
                failing_cells.append(cell)
            elif state == CellState.STRESSED:
                stressed_cells.append(cell)

        # Check for cascade failure
        failure_rate = (len(failing_cells) + len(dead_cells)) / total if total > 0 else 0
        is_cascade = failure_rate > self.cascade_threshold

        if is_cascade:
            self._cascade_detected += 1
            actions.extend(self._cascade_response(failing_cells, dead_cells))
        else:
            # Innate response: handle individual failures
            for cell in failing_cells:
                action = self._innate_response(cell)
                actions.append(action)

        # Trigger tissue-level repairs for dead cells
        health_report = self.organism.system_health_check()

        self.detection_count += len(failing_cells) + len(dead_cells)

        report = {
            "timestamp": time.time(),
            "total_cells": total,
            "healthy": total - len(failing_cells) - len(dead_cells) - len(stressed_cells),
            "stressed": len(stressed_cells),
            "failing": len(failing_cells),
            "dead": len(dead_cells),
            "cascade_detected": is_cascade,
            "actions_taken": actions,
            "system_health": health_report["system_health"]
        }

        self.repair_log.append(report)
        return report

    def _innate_response(self, cell: CellAgent) -> Dict:
        """
        Fast, automatic response to cell failure.
        Like innate immunity - generic but quick.
        """
        action = {
            "type": "innate_response",
            "cell_id": cell.cell_id,
            "timestamp": time.time()
        }

        # Attempt recovery first
        if cell.attempt_recovery():
            action["result"] = "recovered"
            self.repair_count += 1
        else:
            # Mark for replacement at tissue level
            action["result"] = "marked_for_replacement"
            cell.state = CellState.DEAD  # Trigger apoptosis

        # Check if this matches a known threat
        pattern = self._classify_failure(cell)
        if pattern in self.threat_memory:
            sig = self.threat_memory[pattern]
            sig.occurrences += 1
            action["adaptive_match"] = True
            action["known_pattern"] = pattern
        else:
            # New pattern - add to memory (adaptive learning)
            self.threat_memory[pattern] = ThreatSignature(
                signature_id=f"threat-{len(self.threat_memory):04d}",
                pattern=pattern
            )
            action["new_pattern_learned"] = True

        return action

    def _cascade_response(self, failing: List[CellAgent], dead: List[CellAgent]) -> List[Dict]:
        """
        Emergency response to cascade failure.
        Isolates affected regions and triggers mass repair.
        """
        actions = []
        logger.warning(f"CASCADE FAILURE DETECTED: {len(failing)} failing, {len(dead)} dead cells")

        # Prioritize: try to recover failing cells before they die
        for cell in failing:
            cell.attempt_recovery()
            actions.append({
                "type": "cascade_emergency_recovery",
                "cell_id": cell.cell_id,
                "result": "recovery_attempted"
            })
            self.repair_count += 1

        # Dead cells will be replaced by tissue layer health checks
        actions.append({
            "type": "cascade_response_complete",
            "failing_addressed": len(failing),
            "dead_for_replacement": len(dead)
        })

        return actions

    def _classify_failure(self, cell: CellAgent) -> str:
        """Classify the type of failure for adaptive memory."""
        if cell.metrics.success_rate < 0.3:
            return "chronic_failure"
        elif cell.metrics.tasks_failed > 10 and cell.metrics.tasks_processed < 5:
            return "early_death"
        elif cell.metrics.health_score < 0.1:
            return "rapid_degradation"
        else:
            return "general_failure"

    def get_immune_metrics(self) -> Dict:
        return {
            "detections": self.detection_count,
            "repairs": self.repair_count,
            "cascades_detected": self._cascade_detected,
            "known_patterns": len(self.threat_memory),
            "threat_signatures": {
                k: {"occurrences": v.occurrences, "strategy": v.response_strategy}
                for k, v in self.threat_memory.items()
            },
            "repair_log_size": len(self.repair_log)
        }
