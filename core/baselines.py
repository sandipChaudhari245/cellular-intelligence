"""
Baseline Architectures for comparison with Cellular Intelligence.

Implements:
1. FlatArchitecture: All agents at one level, no hierarchy
2. CentralizedArchitecture: Single coordinator with worker agents
3. StaticHierarchy: Fixed tree hierarchy without self-repair

These baselines demonstrate why the bio-inspired approach is superior.
"""

import random
import time
from typing import Dict, List
from dataclasses import dataclass, field


class FlatAgent:
    """Simple agent with no hierarchy or self-repair."""
    def __init__(self, agent_id: str, failure_rate: float = 0.01):
        self.agent_id = agent_id
        self.alive = True
        self.failure_rate = failure_rate
        self.tasks_processed = 0
        self.tasks_failed = 0
        self.health = 1.0

    def process(self, task: Dict) -> Dict:
        if not self.alive:
            return {"status": "failed", "reason": "agent_dead"}
        
        if random.random() < self.failure_rate * (2.0 - self.health):
            self.tasks_failed += 1
            self.health = max(0, self.health - 0.15)
            if self.health <= 0:
                self.alive = False
            return {"status": "failed"}
        
        self.tasks_processed += 1
        self.health = min(1.0, self.health + 0.01)
        complexity = task.get("complexity", 1.0)
        return {"status": "success", "time": complexity * 0.01}


class FlatArchitecture:
    """All agents at one level, random routing, no self-repair."""
    
    def __init__(self, num_agents: int, failure_rate: float = 0.01):
        self.agents = [FlatAgent(f"flat-{i:04d}", failure_rate) for i in range(num_agents)]
        self.total_tasks = 0
        self.total_success = 0
        self.total_failed = 0

    def process_task(self, task: Dict) -> Dict:
        self.total_tasks += 1
        alive = [a for a in self.agents if a.alive]
        if not alive:
            self.total_failed += 1
            return {"status": "system_failure"}
        
        agent = random.choice(alive)
        result = agent.process(task)
        if result["status"] == "success":
            self.total_success += 1
        else:
            self.total_failed += 1
            # No rerouting in flat architecture
        return result

    def inject_fault(self, num_agents: int = 1):
        alive = [a for a in self.agents if a.alive]
        for a in random.sample(alive, min(num_agents, len(alive))):
            a.alive = False
            a.health = 0

    def get_metrics(self) -> Dict:
        alive = sum(1 for a in self.agents if a.alive)
        return {
            "architecture": "flat",
            "total_agents": len(self.agents),
            "alive_agents": alive,
            "total_tasks": self.total_tasks,
            "success_rate": self.total_success / self.total_tasks if self.total_tasks > 0 else 1.0,
            "agent_survival_rate": alive / len(self.agents)
        }


class CentralizedArchitecture:
    """Single coordinator with worker agents. Single point of failure."""

    def __init__(self, num_workers: int, failure_rate: float = 0.01):
        self.coordinator = FlatAgent("coordinator", failure_rate * 0.5)
        self.workers = [FlatAgent(f"worker-{i:04d}", failure_rate) for i in range(num_workers)]
        self.total_tasks = 0
        self.total_success = 0
        self.total_failed = 0

    def process_task(self, task: Dict) -> Dict:
        self.total_tasks += 1

        # Coordinator must be alive to route
        if not self.coordinator.alive:
            self.total_failed += 1
            return {"status": "system_failure", "reason": "coordinator_dead"}

        # Coordinator overhead
        if random.random() < self.coordinator.failure_rate:
            self.coordinator.health -= 0.1
            if self.coordinator.health <= 0:
                self.coordinator.alive = False
                self.total_failed += 1
                return {"status": "system_failure", "reason": "coordinator_crashed"}

        alive_workers = [w for w in self.workers if w.alive]
        if not alive_workers:
            self.total_failed += 1
            return {"status": "system_failure", "reason": "no_workers"}

        # Route to least-loaded worker
        worker = min(alive_workers, key=lambda w: w.tasks_processed)
        result = worker.process(task)
        if result["status"] == "success":
            self.total_success += 1
        else:
            self.total_failed += 1
        return result

    def inject_fault(self, num_agents: int = 1, kill_coordinator: bool = False):
        if kill_coordinator:
            self.coordinator.alive = False
            self.coordinator.health = 0
        else:
            alive = [w for w in self.workers if w.alive]
            for w in random.sample(alive, min(num_agents, len(alive))):
                w.alive = False
                w.health = 0

    def get_metrics(self) -> Dict:
        alive = sum(1 for w in self.workers if w.alive)
        return {
            "architecture": "centralized",
            "coordinator_alive": self.coordinator.alive,
            "total_workers": len(self.workers),
            "alive_workers": alive,
            "total_tasks": self.total_tasks,
            "success_rate": self.total_success / self.total_tasks if self.total_tasks > 0 else 1.0,
            "agent_survival_rate": alive / len(self.workers)
        }


class StaticHierarchy:
    """Fixed tree hierarchy without self-repair or adaptation."""

    def __init__(self, num_agents: int, branching_factor: int = 5, failure_rate: float = 0.01):
        self.failure_rate = failure_rate
        self.agents = [FlatAgent(f"static-{i:04d}", failure_rate) for i in range(num_agents)]
        self.branching_factor = branching_factor
        self.total_tasks = 0
        self.total_success = 0
        self.total_failed = 0

        # Build tree: agents[0] is root, children of i are at i*bf+1..i*bf+bf
        self.root = 0

    def _get_children(self, idx: int) -> List[int]:
        start = idx * self.branching_factor + 1
        end = start + self.branching_factor
        return [i for i in range(start, min(end, len(self.agents)))]

    def _get_leaf_agents(self) -> List[FlatAgent]:
        leaves = []
        for i, agent in enumerate(self.agents):
            children = self._get_children(i)
            if not children and agent.alive:
                leaves.append(agent)
        return leaves

    def process_task(self, task: Dict) -> Dict:
        self.total_tasks += 1

        # Must traverse from root
        if not self.agents[self.root].alive:
            self.total_failed += 1
            return {"status": "system_failure", "reason": "root_dead"}

        # Route to a leaf
        leaves = self._get_leaf_agents()
        if not leaves:
            alive = [a for a in self.agents if a.alive]
            if not alive:
                self.total_failed += 1
                return {"status": "system_failure"}
            leaves = alive

        agent = random.choice(leaves)
        result = agent.process(task)
        if result["status"] == "success":
            self.total_success += 1
        else:
            self.total_failed += 1
        return result

    def inject_fault(self, num_agents: int = 1):
        alive = [a for a in self.agents if a.alive]
        for a in random.sample(alive, min(num_agents, len(alive))):
            a.alive = False
            a.health = 0

    def get_metrics(self) -> Dict:
        alive = sum(1 for a in self.agents if a.alive)
        return {
            "architecture": "static_hierarchy",
            "total_agents": len(self.agents),
            "alive_agents": alive,
            "total_tasks": self.total_tasks,
            "success_rate": self.total_success / self.total_tasks if self.total_tasks > 0 else 1.0,
            "agent_survival_rate": alive / len(self.agents)
        }
