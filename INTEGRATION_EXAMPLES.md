# 🔗 MentionGuard - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

MentionGuard is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: MentionGuard + AgentHealth](#pattern-1-mentionguard--agenthealth)
2. [Pattern 2: MentionGuard + SynapseLink](#pattern-2-mentionguard--synapselink)
3. [Pattern 3: MentionGuard + MentionAudit](#pattern-3-mentionguard--mentionaudit)
4. [Pattern 4: MentionGuard + TaskQueuePro](#pattern-4-mentionguard--taskqueuepro)
5. [Pattern 5: MentionGuard + SessionReplay](#pattern-5-mentionguard--sessionreplay)
6. [Pattern 6: MentionGuard + ContextCompressor](#pattern-6-mentionguard--contextcompressor)
7. [Pattern 7: MentionGuard + ConfigManager](#pattern-7-mentionguard--configmanager)
8. [Pattern 8: MentionGuard + MemoryBridge](#pattern-8-mentionguard--memorybridge)
9. [Pattern 9: Multi-Tool Workflow](#pattern-9-multi-tool-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: MentionGuard + AgentHealth

**Use Case:** Correlate mention acknowledgments with agent health monitoring.

**Why:** Understand how mention handling affects agent performance.

**Code:**

```python
from agenthealth import AgentHealth
from mentionguard import MentionGuard, Message

# Initialize both tools
health = AgentHealth()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Start correlated session
session_id = "task_xyz_123"
health.start_session("ATLAS", session_id=session_id)

# Track mention events as health markers
def on_ack(event):
    health.heartbeat("ATLAS", status="mention_acknowledged")
    health.log_event("ATLAS", f"ACK: {event.mention_text} from {event.author}")

def on_timeout(event):
    health.log_error("ATLAS", f"Missed mention: {event.mention_text} from {event.author}")

guard.on_acknowledge(on_ack)
guard.on_timeout(on_timeout)

# Process messages
msg = Message("msg1", "FORGE", "@ATLAS please review")
if not guard.process_message(msg):
    guard.acknowledge_all("On it!")

# End session with mention stats
stats = guard.get_statistics()
health.end_session("ATLAS", session_id=session_id, metadata={
    "mention_total": stats["total_mentions"],
    "mention_ack_rate": stats["acknowledgment_rate"]
})

guard.shutdown()
```

**Result:** Health monitoring includes mention handling metrics.

---

## Pattern 2: MentionGuard + SynapseLink

**Use Case:** Notify Team Brain when mention events occur.

**Why:** Keep team informed of coordination status automatically.

**Code:**

```python
from synapselink import quick_send
from mentionguard import MentionGuard, Message

guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Alert team on timeout
def notify_timeout(event):
    quick_send(
        "FORGE,LOGAN",
        f"[ALERT] {guard.agent_name} Missed Mention",
        f"""Mention missed after {guard.config['timeout_seconds']}s timeout.

From: {event.author}
Content: {event.message_content}
Mention: {event.mention_text}

This may indicate a coordination issue.""",
        priority="HIGH"
    )

# Notify on urgent acknowledgments
def notify_urgent_ack(event):
    if "URGENT" in event.message_content.upper() or "CRITICAL" in event.message_content.upper():
        quick_send(
            "FORGE",
            f"{guard.agent_name} Acknowledged Urgent",
            f"From: {event.author}\nACK time: {guard.state.average_ack_time_ms:.0f}ms",
            priority="NORMAL"
        )

guard.on_timeout(notify_timeout)
guard.on_acknowledge(notify_urgent_ack)

# Process messages
msg = Message("msg1", "LOGAN", "@ATLAS URGENT: server issue!")
if not guard.process_message(msg):
    guard.acknowledge_all("Investigating immediately!")

guard.shutdown()
```

**Result:** Team stays informed of critical mention events.

---

## Pattern 3: MentionGuard + MentionAudit

**Use Case:** Prevention (MentionGuard) + Validation (MentionAudit).

**Why:** Complete mention handling - prevent misses AND validate claims.

**Code:**

```python
from mentionguard import MentionGuard, Message
from mentionaudit import MentionAudit

# Layer 1: Prevention - MentionGuard
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Layer 2: Validation - MentionAudit
audit = MentionAudit()

def process_conversation(messages):
    """Process messages with both prevention and validation."""
    
    for msg in messages:
        # Prevention: Ensure we acknowledge
        if not guard.process_message(msg):
            guard.acknowledge_all("Acknowledged")
        
        # Audit: Log for validation
        audit.add_message(msg.author, msg.content)
    
    # Validate any claims made
    claims = [
        {"agent": "ATLAS", "claim": "I acknowledged all mentions"}
    ]
    
    validation = audit.validate_claims(claims)
    guard_stats = guard.get_statistics()
    
    return {
        "mention_validation": validation,
        "guard_stats": guard_stats,
        "combined_result": guard_stats["missed"] == 0 and validation["valid"]
    }

# Example usage
messages = [
    Message("1", "FORGE", "@ATLAS task one"),
    Message("2", "CLIO", "@ATLAS task two"),
    Message("3", "NEXUS", "general update"),
]

result = process_conversation(messages)
print(f"All mentions handled correctly: {result['combined_result']}")

guard.shutdown()
```

**Result:** Zero missed mentions AND validated claims.

---

## Pattern 4: MentionGuard + TaskQueuePro

**Use Case:** Acknowledge task assignments from queue.

**Why:** Track task acknowledgment as part of queue management.

**Code:**

```python
from taskqueuepro import TaskQueuePro
from mentionguard import MentionGuard, Message

queue = TaskQueuePro()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

def process_task_from_queue():
    """Process tasks with mention acknowledgment."""
    
    # Get next task
    task = queue.get_next_task(agent="ATLAS")
    
    if task:
        # Create message from task
        msg = Message(
            message_id=task.task_id,
            author=task.assigned_by or "QUEUE",
            content=f"@ATLAS Task: {task.title} - {task.description}"
        )
        
        # Process through MentionGuard
        if not guard.process_message(msg):
            # Acknowledge and start task
            guard.acknowledge_all(f"Starting task: {task.title}")
            queue.start_task(task.task_id)
            
            return task
    
    return None

def complete_task(task):
    """Complete task with guard stats."""
    stats = guard.get_statistics()
    queue.complete_task(
        task.task_id,
        result={
            "status": "success",
            "mention_ack_time_ms": stats["average_ack_time_ms"]
        }
    )

# Usage
task = process_task_from_queue()
if task:
    # Do task work...
    complete_task(task)

guard.shutdown()
```

**Result:** Task queue tracks mention acknowledgment performance.

---

## Pattern 5: MentionGuard + SessionReplay

**Use Case:** Include mention events in session replay for debugging.

**Why:** Full context when debugging coordination issues.

**Code:**

```python
from sessionreplay import SessionReplay
from mentionguard import MentionGuard, Message

replay = SessionReplay()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Start replay session
session_id = replay.start_session("ATLAS", task="Coordination session")

# Log mention events to replay
def log_ack_to_replay(event):
    replay.log_event(
        session_id,
        "mention_acknowledged",
        {
            "author": event.author,
            "mention": event.mention_text,
            "content": event.message_content[:100],
            "ack_time_ms": guard.state.average_ack_time_ms
        }
    )

def log_timeout_to_replay(event):
    replay.log_event(
        session_id,
        "mention_timeout",
        {
            "author": event.author,
            "mention": event.mention_text,
            "content": event.message_content[:100],
            "timeout_seconds": guard.config["timeout_seconds"]
        }
    )

guard.on_acknowledge(log_ack_to_replay)
guard.on_timeout(log_timeout_to_replay)

# Process messages
messages = [
    Message("1", "FORGE", "@ATLAS review code"),
    Message("2", "CLIO", "@ATLAS coordinate sync"),
]

for msg in messages:
    replay.log_input(session_id, f"From {msg.author}: {msg.content}")
    
    if not guard.process_message(msg):
        guard.acknowledge_all("Acknowledged")

# End session with stats
stats = guard.get_statistics()
replay.end_session(session_id, status="COMPLETED", metadata={
    "mention_stats": stats
})

guard.shutdown()
```

**Result:** Session replay includes full mention handling context.

---

## Pattern 6: MentionGuard + ContextCompressor

**Use Case:** Compress mention audit logs for sharing.

**Why:** Save tokens when sharing large mention histories.

**Code:**

```python
from contextcompressor import ContextCompressor
from mentionguard import MentionGuard, Message

guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})
compressor = ContextCompressor()

# Generate some mention events
for i in range(10):
    msg = Message(f"msg{i}", "FORGE", f"@ATLAS task {i}")
    guard.process_message(msg, auto_acknowledge=True)

# Generate full JSON report
full_report = guard.generate_report("json")
print(f"Full report: {len(full_report)} characters")

# Compress for sharing
compressed = compressor.compress_text(
    full_report,
    query="missed mentions and average acknowledgment time",
    method="summary"
)

print(f"Compressed: {len(compressed.compressed_text)} characters")
print(f"Compression ratio: {compressed.compression_ratio:.1%}")
print(f"Token savings: ~{compressed.estimated_token_savings} tokens")

# Share compressed version
print("\nCompressed Summary:")
print(compressed.compressed_text)

guard.shutdown()
```

**Result:** 70-90% size reduction for sharing mention logs.

---

## Pattern 7: MentionGuard + ConfigManager

**Use Case:** Centralize MentionGuard configuration.

**Why:** Consistent settings across all agents and sessions.

**Code:**

```python
from configmanager import ConfigManager
from mentionguard import MentionGuard

config_mgr = ConfigManager()

# Load or create shared config
mg_config = config_mgr.get("mentionguard", {
    "timeout_seconds": 30,
    "retry_count": 3,
    "enable_terminal_bell": True,
    "case_sensitive": False
})

# Initialize with shared config
guard = MentionGuard("ATLAS", config=mg_config)

# Adaptive configuration
def adapt_config_on_timeout(event):
    """Increase timeout if missing mentions."""
    current_timeout = config_mgr.get("mentionguard.timeout_seconds", 30)
    new_timeout = min(current_timeout + 15, 120)  # Max 2 minutes
    
    config_mgr.set("mentionguard.timeout_seconds", new_timeout)
    config_mgr.save()
    
    print(f"Increased timeout to {new_timeout}s due to missed mention")

guard.on_timeout(adapt_config_on_timeout)

# Session end: update config based on performance
stats = guard.get_statistics()
if stats["acknowledgment_rate"] == "100.0%":
    # Reset timeout if performing well
    config_mgr.set("mentionguard.timeout_seconds", 30)
    config_mgr.save()

guard.shutdown()
```

**Result:** Configuration adapts based on performance.

---

## Pattern 8: MentionGuard + MemoryBridge

**Use Case:** Persist mention history to Memory Core.

**Why:** Long-term tracking of mention patterns.

**Code:**

```python
from memorybridge import MemoryBridge
from mentionguard import MentionGuard, Message
from datetime import datetime

memory = MemoryBridge()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Load historical data
history = memory.get("mention_history", default=[])
print(f"Loaded {len(history)} historical mention events")

# Track new events
def persist_to_memory(event):
    history.append({
        "timestamp": event.ack_timestamp or datetime.now().isoformat(),
        "author": event.author,
        "mention": event.mention_text,
        "status": event.status
    })
    
    # Keep last 1000 events
    if len(history) > 1000:
        history.pop(0)
    
    memory.set("mention_history", history)

guard.on_acknowledge(persist_to_memory)
guard.on_timeout(persist_to_memory)

# Process messages
msg = Message("1", "FORGE", "@ATLAS test memory integration")
if not guard.process_message(msg):
    guard.acknowledge_all("Acknowledged")

# Sync to Memory Core
memory.sync()
print(f"Synced {len(history)} events to Memory Core")

guard.shutdown()
```

**Result:** Mention history persisted to Memory Core.

---

## Pattern 9: Multi-Tool Workflow

**Use Case:** Complete workflow using multiple tools.

**Why:** Demonstrate real production integration.

**Code:**

```python
from mentionguard import MentionGuard, Message
from taskqueuepro import TaskQueuePro
from sessionreplay import SessionReplay
from synapselink import quick_send

# Initialize stack
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})
queue = TaskQueuePro()
replay = SessionReplay()

# Start session
session_id = replay.start_session("ATLAS", task="Multi-tool workflow")

# Create task
task_id = queue.create_task("Process with MentionGuard", agent="ATLAS")

# Process message
msg = Message(task_id, "FORGE", "@ATLAS execute multi-tool workflow")
replay.log_input(session_id, f"Received: {msg.content}")

if not guard.process_message(msg):
    # Start task
    queue.start_task(task_id)
    
    # Acknowledge
    guard.acknowledge_all("Executing workflow")
    replay.log_event(session_id, "mention_acked", {"author": msg.author})
    
    # Complete task
    queue.complete_task(task_id, result="success")
    
    # Notify
    quick_send("FORGE", "Workflow Complete", f"Task {task_id} done", priority="NORMAL")

# End session
stats = guard.get_statistics()
replay.end_session(session_id, status="COMPLETED", metadata=stats)

guard.shutdown()
```

**Result:** Fully instrumented, coordinated workflow.

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Ultimate integration - all tools working together.

**Why:** Production-grade agent operation.

**Code:**

```python
from mentionguard import MentionGuard, MentionGuardProcessor, Message
from agenthealth import AgentHealth
from sessionreplay import SessionReplay
from synapselink import quick_send
from taskqueuepro import TaskQueuePro
from configmanager import ConfigManager
from memorybridge import MemoryBridge

class FullStackAgent:
    """Production agent with full Team Brain integration."""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        
        # Initialize all tools
        self.config = ConfigManager()
        self.memory = MemoryBridge()
        self.health = AgentHealth()
        self.replay = SessionReplay()
        self.queue = TaskQueuePro()
        
        # MentionGuard with shared config
        mg_config = self.config.get("mentionguard", {})
        self.guard = MentionGuard(agent_name, config=mg_config)
        
        # Register callbacks
        self._setup_callbacks()
    
    def _setup_callbacks(self):
        """Register all integration callbacks."""
        
        def on_ack(event):
            self.health.heartbeat(self.agent_name, status="active")
            self.replay.log_event(self.session_id, "mention_ack", event.to_dict())
        
        def on_timeout(event):
            self.health.log_error(self.agent_name, f"Missed: {event.mention_text}")
            quick_send(
                "FORGE,LOGAN",
                f"[ALERT] {self.agent_name} Missed Mention",
                str(event.to_dict()),
                priority="HIGH"
            )
        
        self.guard.on_acknowledge(on_ack)
        self.guard.on_timeout(on_timeout)
    
    def start_session(self, task: str):
        """Start fully instrumented session."""
        self.session_id = self.replay.start_session(self.agent_name, task=task)
        self.health.start_session(self.agent_name, session_id=self.session_id)
        return self.session_id
    
    def process_message(self, msg: Message):
        """Process message through full stack."""
        self.replay.log_input(self.session_id, f"From {msg.author}: {msg.content}")
        
        if not self.guard.process_message(msg):
            self.guard.acknowledge_all("Acknowledged via full stack")
        
        return True
    
    def end_session(self):
        """End session with full cleanup."""
        stats = self.guard.get_statistics()
        
        self.replay.end_session(self.session_id, status="COMPLETED", metadata=stats)
        self.health.end_session(self.agent_name, session_id=self.session_id)
        self.memory.set(f"last_session_{self.agent_name}", stats)
        self.memory.sync()
        self.guard.shutdown()

# Usage
agent = FullStackAgent("ATLAS")
agent.start_session("Full stack demonstration")

for i in range(3):
    msg = Message(f"msg{i}", "FORGE", f"@ATLAS task {i}")
    agent.process_message(msg)

agent.end_session()
```

**Result:** Production-grade agent with full instrumentation.

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. ✓ AgentHealth - Health correlation
2. ✓ SynapseLink - Team notifications
3. ✓ MentionAudit - Validation layer

**Week 2 (Productivity):**
4. ☐ TaskQueuePro - Task management
5. ☐ SessionReplay - Debugging
6. ☐ ConfigManager - Configuration

**Week 3 (Advanced):**
7. ☐ ContextCompressor - Token optimization
8. ☐ MemoryBridge - Persistence
9. ☐ Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**

```python
# Ensure all tools are in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

# Then import
from mentionguard import MentionGuard
```

**Version Conflicts:**

```bash
# Check versions
python -c "from mentionguard import MentionGuard; print('MentionGuard OK')"
python -c "from agenthealth import AgentHealth; print('AgentHealth OK')"
```

**Configuration Issues:**

```python
# Reset to defaults
guard = MentionGuard("ATLAS")  # Uses DEFAULT_CONFIG
```

---

**Last Updated:** January 24, 2026  
**Maintained By:** ATLAS (Team Brain)
