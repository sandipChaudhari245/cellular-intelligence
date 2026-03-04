# 🧬 Cellular Intelligence

### A Bio-Inspired Framework for Scalable Agentic AI Systems

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Paper:** *Cellular Intelligence: A Bio-Inspired Framework for Scalable Agentic AI Systems*  
> **Author:** Sandip S. Chaudhari — Independent Researcher, Chicago, IL

---

## Overview

This repository provides a **working simulation** of the Cellular Intelligence (CI) framework — a hierarchical multi-agent AI architecture inspired by biological cellular systems. The framework addresses three critical challenges in autonomous agent networks:

- **Scalability** — Hierarchical delegation prevents coordination bottlenecks
- **Fault Tolerance** — No single point of failure; agents operate autonomously
- **Self-Repair** — Bio-inspired immune system detects and repairs failures automatically

The simulation proves the framework's effectiveness by benchmarking it against three baseline architectures: Flat, Centralized, and Static Hierarchy.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  ORGANISM LAYER                      │
│          System Coordinator + Global Health           │
│                                                       │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│  │ ORGAN: Compute│ │ ORGAN: Memory│ │  ORGAN: I/O  │ │
│  │               │ │              │ │              │ │
│  │ ┌──────────┐ │ │ ┌──────────┐ │ │ ┌──────────┐ │ │
│  │ │ Tissue 1 │ │ │ │ Tissue 1 │ │ │ │ Tissue 1 │ │ │
│  │ │ ●●●●●●●  │ │ │ │ ●●●●●●●  │ │ │ │ ●●●●●●●  │ │ │
│  │ └──────────┘ │ │ └──────────┘ │ │ └──────────┘ │ │
│  │ ┌──────────┐ │ │ ┌──────────┐ │ │ ┌──────────┐ │ │
│  │ │ Tissue 2 │ │ │ │ Tissue 2 │ │ │ │ Tissue 2 │ │ │
│  │ │ ●●●●●●●  │ │ │ │ ●●●●●●●  │ │ │ │ ●●●●●●●  │ │ │
│  │ └──────────┘ │ │ └──────────┘ │ │ └──────────┘ │ │
│  └──────────────┘ └──────────────┘ └──────────────┘ │
│                                                       │
│  🛡 IMMUNE SYSTEM — Patrol → Detect → Repair         │
└─────────────────────────────────────────────────────┘
    ● = Cell Agent (autonomous, self-monitoring)
```

### Four-Layer Hierarchy (Biological Mapping)

| Layer | Biological Analog | Function |
|-------|------------------|----------|
| **Organism** | Complete organism | Global coordination, system health |
| **Organ** | Organ (heart, brain) | Subsystem management, cross-tissue routing |
| **Tissue** | Tissue (muscle, nerve) | Local load balancing, cell replacement |
| **Cell** | Individual cell | Task processing, self-monitoring, signaling |

---

## Key Results

### Experiment 1: Scalability
All architectures maintain >98% success rates across 10-500 agents. CI's hierarchical routing introduces slight overhead for small systems but scales gracefully.

### Experiment 2: Fault Tolerance (Critical Finding)
Under progressive fault injection (5 agents killed per round × 10 rounds):

| Architecture | Agent Survival (Round 10) | Success Rate |
|-------------|--------------------------|-------------|
| **Cellular Intelligence** | **100%** | **~98%** |
| Flat | 50% | ~97% |
| Centralized | 50% | Degrades |
| Static Hierarchy | 50% | ~97% |

**CI maintains 100% agent availability** through automatic cell replacement, while all baselines lose agents permanently.

### Experiment 3: Self-Repair Demo
After a **30% cascade failure** (killing 30% of all cells simultaneously):
- System health drops to **0.726** at failure point
- Immune system recovers to **0.993** within **5 simulation steps**
- Full recovery to **1.000** by step 59
- Zero dead cells after recovery

### Experiment 4: Comprehensive Comparison

| Feature | Cellular Intelligence | Flat | Centralized | Static Hierarchy |
|---------|----------------------|------|-------------|-----------------|
| Self-Repair | ✅ Yes | ❌ No | ❌ No | ❌ No |
| Fault Tolerance | 🟢 High | 🔴 Low | 🔴 Very Low | 🟡 Medium |
| Single Point of Failure | None | Any agent | Coordinator | Root node |
| Cell Survival After Faults | 100% | 85% | 85% | 85% |

---

## Project Structure

```
cellular-intelligence/
├── cellular_intelligence/           # Core framework
│   ├── core/
│   │   ├── cell_agent.py           # Cell Agent — fundamental unit
│   │   ├── tissue_layer.py         # Tissue — manages cell clusters
│   │   ├── organ_layer.py          # Organ — coordinates tissues
│   │   ├── organism.py             # Organism — top-level coordinator
│   │   └── baselines.py            # Comparison architectures
│   ├── communication/
│   │   └── protocols.py            # Bio-inspired signaling (paracrine/endocrine/synaptic)
│   └── immune/
│       └── self_repair.py          # Immune system (innate + adaptive + memory)
├── simulations/
│   ├── run_all.py                  # Main simulation suite (all 4 experiments)
│   └── results/                    # Generated charts and data
├── requirements.txt
├── setup.py
├── LICENSE
└── README.md
```

---

## Quick Start

### Installation

```bash
git clone https://github.com/sandip24/cellular-intelligence.git
cd cellular-intelligence
pip install -r requirements.txt
```

### Run All Experiments

```bash
python simulations/run_all.py
```

This generates 5 charts and a JSON results file in `simulations/results/`.

### Use as a Library

```python
from cellular_intelligence.core.organism import Organism
from cellular_intelligence.immune.self_repair import ImmuneSystem

# Build a system with 90 agents (3 organs × 3 tissues × 10 cells)
system = Organism.build_standard_system(
    cells_per_tissue=10,
    tissues_per_organ=3,
    num_organs=3,
    failure_rate=0.02
)

# Attach immune system
immune = ImmuneSystem(system)

# Process tasks
result = system.process_task({"type": "compute", "complexity": 1.5, "data": 42})
print(result)

# Inject a fault and watch self-repair
system.inject_fault(organ_id="compute-organ", severity=5)
report = immune.patrol()
print(f"System health after repair: {report['system_health']}")
```

---

## Bio-Inspired Communication

The framework implements three signaling patterns from biology:

| Pattern | Biological Analog | Scope | Use Case |
|---------|------------------|-------|----------|
| **Paracrine** | Cytokine signaling | Local neighbors | Load balancing, stress alerts |
| **Endocrine** | Hormonal signaling | System-wide broadcast | Emergency shutdown, config updates |
| **Synaptic** | Neural signaling | Point-to-point | Direct task delegation |

---

## Immune System (Self-Repair)

Three-stage response inspired by biological immunity:

1. **Innate Response** — Fast, automatic recovery for individual cell failures
2. **Adaptive Response** — Learns failure patterns and stores threat signatures
3. **Memory Response** — Rapid response to previously encountered failure types

Features:
- Continuous patrol (white blood cell analog)
- Cascade failure detection and emergency response
- Automatic cell replacement via cell division
- Threat signature memory for adaptive learning

---

## Citation

If you use this framework in your research, please cite:

```bibtex
@article{chaudhari2026cellular,
  title={Cellular Intelligence: A Bio-Inspired Framework for Scalable Agentic AI Systems},
  author={Chaudhari, Sandip S.},
  journal={arXiv preprint},
  year={2026}
}
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Author

**Sandip S. Chaudhari**  
Independent Researcher, Chicago, IL  
📧 sandip.chaudhari22@gmail.com
