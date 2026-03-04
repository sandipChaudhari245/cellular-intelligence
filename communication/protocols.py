"""
Communication Protocols - Bio-inspired signaling between agents.

Implements three communication patterns from the paper:
1. Paracrine Signaling: Local broadcast to nearby cells
2. Endocrine Signaling: System-wide broadcast via organ/organism level
3. Synaptic Signaling: Direct point-to-point communication

Also implements the message format and routing logic.
"""

import time
import uuid
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field


class SignalType(Enum):
    PARACRINE = "paracrine"    # Local neighborhood
    ENDOCRINE = "endocrine"    # System-wide broadcast
    SYNAPTIC = "synaptic"      # Direct point-to-point
    AUTOCRINE = "autocrine"    # Self-signaling


@dataclass
class Message:
    """Standard message format for inter-agent communication."""
    msg_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    sender_id: str = ""
    receiver_id: str = ""  # Empty for broadcast
    signal_type: SignalType = SignalType.PARACRINE
    payload: Dict = field(default_factory=dict)
    priority: int = 0  # 0=normal, 1=high, 2=critical
    timestamp: float = field(default_factory=time.time)
    ttl: int = 3  # Time-to-live (hop count)
    hops: int = 0

    def to_dict(self) -> Dict:
        return {
            "msg_id": self.msg_id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "signal_type": self.signal_type.value,
            "payload": self.payload,
            "priority": self.priority,
            "timestamp": self.timestamp,
            "ttl": self.ttl,
            "hops": self.hops
        }


class CommunicationBus:
    """
    Central communication bus that routes messages between agents
    using bio-inspired signaling patterns.
    """

    def __init__(self):
        self.message_log: List[Message] = []
        self.total_messages = 0
        self.total_bytes = 0
        self._latencies: List[float] = []

    def send_paracrine(self, sender, message: Message):
        """Local broadcast to cell neighbors only."""
        message.signal_type = SignalType.PARACRINE
        message.sender_id = sender.cell_id
        delivered = 0
        for neighbor in sender.neighbors:
            if message.hops < message.ttl:
                msg_copy = Message(
                    sender_id=message.sender_id,
                    signal_type=message.signal_type,
                    payload=message.payload.copy(),
                    priority=message.priority,
                    ttl=message.ttl,
                    hops=message.hops + 1
                )
                neighbor.receive_message(msg_copy.to_dict())
                delivered += 1
        self.total_messages += delivered
        self.message_log.append(message)
        return delivered

    def send_endocrine(self, organism, message: Message):
        """System-wide broadcast through all organs/tissues/cells."""
        message.signal_type = SignalType.ENDOCRINE
        delivered = 0
        all_cells = organism.get_all_cells()
        for cell in all_cells:
            if cell.cell_id != message.sender_id:
                cell.receive_message(message.to_dict())
                delivered += 1
        self.total_messages += delivered
        self.message_log.append(message)
        return delivered

    def send_synaptic(self, sender, receiver, message: Message):
        """Direct point-to-point communication."""
        message.signal_type = SignalType.SYNAPTIC
        message.sender_id = sender.cell_id
        message.receiver_id = receiver.cell_id
        receiver.receive_message(message.to_dict())
        self.total_messages += 1
        self.message_log.append(message)
        return 1

    def get_metrics(self) -> Dict:
        return {
            "total_messages": self.total_messages,
            "log_size": len(self.message_log),
            "by_type": {
                st.value: sum(1 for m in self.message_log if m.signal_type == st)
                for st in SignalType
            }
        }
