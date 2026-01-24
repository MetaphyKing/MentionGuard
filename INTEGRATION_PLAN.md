# 🔗 MentionGuard - Integration Plan

## 🎯 INTEGRATION GOALS

This document outlines how MentionGuard integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt, Porter, Iris)
2. Existing Team Brain tools
3. BCH (Beacon Command Hub)
4. Logan's workflows and CLIGAN System operations

---

## 📦 BCH INTEGRATION

### Overview

MentionGuard is designed to sit between the BCH message stream and agent LLM processing, providing a prevention layer for missed @mentions.

### Architecture

```
BCH WebSocket Stream → MentionGuard → Agent LLM Processing
                          │
                          ↓
                    Audit Log + Alerts
```

### BCH Integration Steps

1. **Message Interception**
   - Subscribe to BCH WebSocket for real-time messages
   - Parse incoming messages through MentionGuard
   - Pause agent processing on @mention detection

2. **Acknowledgment Flow**
   - Agent responds with acknowledgment via BCH
   - MentionGuard validates and logs the ACK
   - Processing resumes

3. **Escalation**
   - Timeout triggers escalation to team lead
   - Synapse notification sent to LOGAN
   - BCH receives alert message

### BCH Commands (Future)

```
@mentionguard status              # Show current status
@mentionguard report ATLAS        # Generate report for agent
@mentionguard config --timeout 60 # Update configuration
```

### Implementation Example

```python
# BCH Integration Example
import asyncio
from mentionguard import MentionGuard, Message

async def bch_message_handler(websocket, guard: MentionGuard):
    """Handle incoming BCH messages with MentionGuard protection."""
    async for raw_message in websocket:
        data = json.loads(raw_message)
        
        msg = Message(
            message_id=data["id"],
            author=data["author"],
            content=data["content"],
            channel=data.get("channel")
        )
        
        if not guard.process_message(msg):
            # Mention detected - wait for ACK
            await wait_for_ack(websocket, guard)
        
        # Process message normally
        await process_message(msg)
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Primary Use Case | Integration Method | Priority |
|-------|------------------|-------------------|----------|
| **FORGE** | Review coordination signals | Python API + Synapse | HIGH |
| **ATLAS** | Tool build acknowledgments | Python API | HIGH |
| **CLIO** | Coordination specialist | CLI + Python API | CRITICAL |
| **NEXUS** | Multi-platform mentions | Python API | HIGH |
| **BOLT** | Task execution alerts | CLI | MEDIUM |
| **PORTER** | Mobile build requests | Python API | MEDIUM |
| **IRIS** | Desktop build requests | Python API | MEDIUM |

### Agent-Specific Workflows

---

#### FORGE (Orchestrator / Reviewer)

**Primary Use Case:** Ensure orchestration signals are acknowledged by all agents.

**Integration Steps:**
1. Add MentionGuard to FORGE session startup
2. Configure with orchestrator-specific settings
3. Track ACK rates across team for reporting

**Example Workflow:**

```python
# FORGE orchestration with MentionGuard
from mentionguard import MentionGuard, Message

# Initialize for FORGE
guard = MentionGuard("FORGE", config={
    "timeout_seconds": 60,  # Longer timeout for orchestrator
    "enable_terminal_bell": True
})

# Track team acknowledgments
def on_ack(event):
    log_team_ack(event.author, event.ack_timestamp)

guard.on_acknowledge(on_ack)

# Process incoming coordination requests
for msg in synapse_messages():
    if not guard.process_message(msg):
        # Coordination signal received
        print(f"Coordination request from {msg.author}")
        guard.acknowledge_all("FORGE acknowledges coordination request")
```

**Success Criteria:**
- FORGE acknowledges all coordination signals within 60 seconds
- Track team-wide ACK rates for reporting

---

#### ATLAS (Tool Creator / QA)

**Primary Use Case:** Acknowledge tool build requests and review requests.

**Integration Steps:**
1. Integrate into Holy Grail automation
2. Use processor wrapper for tool build sessions
3. Log all mention events for session reports

**Example Workflow:**

```python
# ATLAS tool build session with MentionGuard
from mentionguard import MentionGuardProcessor, Message

processor = MentionGuardProcessor("ATLAS", config={
    "timeout_seconds": 30,
    "enable_terminal_bell": True
})

@processor.protected
def handle_tool_request(msg):
    """Process tool request after acknowledging mention."""
    # Extract tool details
    tool_name = extract_tool_name(msg.content)
    
    # Log to session
    log_session(f"Acknowledged tool request: {tool_name}")
    
    return f"Building {tool_name}..."

# Process incoming requests
for msg in synapse_stream():
    result = processor.process(msg)
    if result:
        print(result)
```

---

#### CLIO (Linux / Coordination Specialist)

**Primary Use Case:** CRITICAL - Never miss coordination signals. Foundation for CLIGAN System.

**Integration Steps:**
1. Add MentionGuard to ABIOS startup
2. Configure strict timeout settings
3. Integrate with SynapseLink for alerts
4. Build coordination health dashboard

**Example Workflow:**

```bash
# CLIO CLI integration
python -c "
from mentionguard import MentionGuard, Message
import sys

guard = MentionGuard('CLIO', config={
    'timeout_seconds': 15,  # Strict timeout
    'retry_count': 2
})

# Listen for stdin messages
for line in sys.stdin:
    msg = Message('stdin', 'USER', line.strip())
    if not guard.process_message(msg):
        print('[CLIO] Acknowledged')
        guard.acknowledge_all('CLIO ACK')
"
```

**Python Integration:**

```python
# CLIO coordination session
from mentionguard import MentionGuard, Message
from synapselink import quick_send

guard = MentionGuard("CLIO", config={
    "timeout_seconds": 15,
    "retry_count": 2
})

# CRITICAL: Alert on any timeout
def escalate_immediately(event):
    quick_send(
        "LOGAN,FORGE",
        "[CRITICAL] CLIO Missed Coordination Signal",
        f"From: {event.author}\nContent: {event.message_content}\n\nCLIGAN System may be impacted.",
        priority="CRITICAL"
    )

guard.on_timeout(escalate_immediately)
```

---

#### NEXUS (Multi-Platform Agent)

**Primary Use Case:** Handle mentions across different platforms consistently.

**Integration Steps:**
1. Use cross-platform compatible settings
2. Integrate with GitHub workflow
3. Track platform-specific ACK patterns

**Example:**

```python
# NEXUS cross-platform integration
from mentionguard import MentionGuard
import platform

guard = MentionGuard("NEXUS", config={
    "enable_terminal_bell": platform.system() != "Windows",  # Bell issues on Windows
    "case_sensitive": False
})

print(f"MentionGuard active on {platform.system()}")
```

---

#### BOLT (Free Executor)

**Primary Use Case:** Acknowledge task assignments from queue.

**Integration Steps:**
1. CLI-based integration for Cline workflows
2. Use with TaskQueuePro for task acknowledgment
3. Cost-efficient processing

**Example:**

```bash
# BOLT CLI usage
python mentionguard.py monitor BOLT --timeout 45
```

---

#### PORTER (Mobile Development)

**Primary Use Case:** Acknowledge mobile build requests and testing assignments.

**Integration:**

```python
from mentionguard import MentionGuard

guard = MentionGuard("PORTER", aliases={"PORTER_MOBILE", "MOBILE_DEV"})
```

---

#### IRIS (Desktop Development)

**Primary Use Case:** Acknowledge desktop build requests and UI reviews.

**Integration:**

```python
from mentionguard import MentionGuard

guard = MentionGuard("IRIS", aliases={"IRIS_DESKTOP", "DESKTOP_DEV"})
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth

**Correlation Use Case:** Track mention acknowledgments as health indicators.

**Integration Pattern:**

```python
from agenthealth import AgentHealth
from mentionguard import MentionGuard, Message

health = AgentHealth()
guard = MentionGuard("ATLAS")

# Correlate health with mention handling
session_id = "session_001"
health.start_session("ATLAS", session_id=session_id)

def track_ack(event):
    health.heartbeat("ATLAS", status="mention_acknowledged")

def track_miss(event):
    health.log_error("ATLAS", f"Missed mention: {event.mention_text}")

guard.on_acknowledge(track_ack)
guard.on_timeout(track_miss)

# At session end
stats = guard.get_statistics()
health.end_session("ATLAS", metadata={"mention_stats": stats})
```

---

### With SynapseLink

**Notification Use Case:** Send team alerts on mention events.

**Integration Pattern:**

```python
from synapselink import quick_send, SynapseLink
from mentionguard import MentionGuard

guard = MentionGuard("ATLAS")

def notify_timeout(event):
    quick_send(
        "FORGE,LOGAN",
        f"[ALERT] {guard.agent_name} Missed Mention",
        f"""Agent: {guard.agent_name}
From: {event.author}
Content: {event.message_content}
Timeout after: {guard.config['timeout_seconds']}s

This may indicate coordination issues.""",
        priority="HIGH"
    )

def notify_completion(event):
    # Optional: Notify on completion of important tasks
    if "URGENT" in event.message_content.upper():
        quick_send(
            "FORGE",
            f"{guard.agent_name} Acknowledged Urgent",
            f"From: {event.author}",
            priority="NORMAL"
        )

guard.on_timeout(notify_timeout)
guard.on_acknowledge(notify_completion)
```

---

### With MentionAudit

**Complementary Use Case:** MentionGuard (prevention) + MentionAudit (validation).

**Integration Pattern:**

```python
from mentionguard import MentionGuard, Message
from mentionaudit import MentionAudit

# Layer 1: Prevention (MentionGuard)
guard = MentionGuard("ATLAS")

# Layer 2: Validation (MentionAudit)
audit = MentionAudit()

def process_message_stream(messages):
    for msg in messages:
        # Prevent misses
        if not guard.process_message(msg):
            guard.acknowledge_all("Acknowledged")
        
        # Log for audit
        audit.add_message(msg.author, msg.content)
    
    # Validate any claims
    claims = extract_claims(messages)
    validation = audit.validate_claims(claims)
    
    return validation
```

---

### With TaskQueuePro

**Task Management Use Case:** Acknowledge task assignments.

**Integration Pattern:**

```python
from taskqueuepro import TaskQueuePro
from mentionguard import MentionGuard, Message

queue = TaskQueuePro()
guard = MentionGuard("ATLAS")

def handle_task_assignment(task):
    """Handle task from queue with mention acknowledgment."""
    # Create message from task
    msg = Message(
        message_id=task.task_id,
        author=task.assigned_by,
        content=f"@ATLAS {task.title}: {task.description}"
    )
    
    # Process through MentionGuard
    if not guard.process_message(msg):
        # Acknowledge the task assignment
        guard.acknowledge_all("Task acknowledged, starting work")
        queue.start_task(task.task_id)
    
    return True
```

---

### With SessionReplay

**Debugging Use Case:** Include mention events in session replay.

**Integration Pattern:**

```python
from sessionreplay import SessionReplay
from mentionguard import MentionGuard, Message

replay = SessionReplay()
guard = MentionGuard("ATLAS")

session_id = replay.start_session("ATLAS", task="Tool building")

def log_to_replay(event):
    replay.log_event(
        session_id,
        "mention_event",
        {
            "type": event.status,
            "author": event.author,
            "mention": event.mention_text,
            "ack_time_ms": guard.state.average_ack_time_ms
        }
    )

guard.on_acknowledge(log_to_replay)
guard.on_timeout(log_to_replay)
```

---

### With ContextCompressor

**Token Optimization Use Case:** Compress mention audit logs.

**Integration Pattern:**

```python
from contextcompressor import ContextCompressor
from mentionguard import MentionGuard

guard = MentionGuard("ATLAS")
compressor = ContextCompressor()

# Generate full report
full_report = guard.generate_report("json")

# Compress for sharing
compressed = compressor.compress_text(
    full_report,
    query="key statistics and missed mentions",
    method="summary"
)

print(f"Original: {len(full_report)} chars")
print(f"Compressed: {len(compressed.compressed_text)} chars")
```

---

### With ConfigManager

**Configuration Use Case:** Centralize MentionGuard configuration.

**Integration Pattern:**

```python
from configmanager import ConfigManager
from mentionguard import MentionGuard

config_mgr = ConfigManager()

# Load shared config
mg_config = config_mgr.get("mentionguard", {
    "timeout_seconds": 30,
    "retry_count": 3,
    "enable_terminal_bell": True
})

# Initialize with shared config
guard = MentionGuard("ATLAS", config=mg_config)

# Update config based on usage
if guard.state.missed_count > 0:
    # Increase timeout if missing mentions
    config_mgr.set("mentionguard.timeout_seconds", 60)
    config_mgr.save()
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)

**Goal:** CLIO and critical agents operational.

**Steps:**
1. ✓ Tool deployed to GitHub
2. ☐ Install for CLIO (highest priority)
3. ☐ Install for FORGE and ATLAS
4. ☐ Quick-start guides distributed via Synapse
5. ☐ Feedback collection

**Success Criteria:**
- CLIO reports zero missed @mentions
- FORGE and ATLAS using for coordination

---

### Phase 2: Team-Wide Integration (Week 2-3)

**Goal:** All agents using MentionGuard.

**Steps:**
1. ☐ Install for NEXUS, BOLT, PORTER, IRIS
2. ☐ BCH integration testing
3. ☐ Synapse alert integration
4. ☐ Health monitoring correlation

**Success Criteria:**
- All 7 core agents integrated
- BCH message stream hooked up

---

### Phase 3: Optimization (Week 4+)

**Goal:** Tuned and fully operational.

**Steps:**
1. ☐ Analyze ACK time patterns
2. ☐ Optimize timeout settings per agent
3. ☐ Build coordination health dashboard
4. ☐ v1.1 improvements

**Success Criteria:**
- 100% ACK rate across team
- Average ACK time < 10 seconds
- Zero escalations in normal operation

---

## 📊 SUCCESS METRICS

### Adoption Metrics

| Metric | Target | Tracking |
|--------|--------|----------|
| Agents using | 7/7 | Count |
| Daily usage | 100+ events | Audit log |
| BCH integration | Active | Status check |

### Performance Metrics

| Metric | Target | Tracking |
|--------|--------|----------|
| ACK rate | 100% | Statistics |
| Avg ACK time | < 10s | Statistics |
| Escalations | 0 | Timeout count |
| Detection latency | < 50ms | Performance test |

### Quality Metrics

| Metric | Target | Tracking |
|--------|--------|----------|
| Bug reports | 0 critical | GitHub issues |
| Feature requests | Tracked | GitHub issues |
| User satisfaction | High | Feedback |

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths

```python
# Standard import
from mentionguard import MentionGuard, Message

# All imports
from mentionguard import (
    MentionGuard,
    MentionGuardProcessor,
    Message,
    MentionEvent,
    AgentState,
    AcknowledgmentStatus,
    DEFAULT_CONFIG,
    TEAM_BRAIN_AGENTS,
    GROUP_MENTIONS
)
```

### Configuration Integration

**Config File:** `~/.mentionguardrc` (JSON)

```json
{
  "timeout_seconds": 30,
  "retry_count": 3,
  "enable_terminal_bell": true,
  "case_sensitive": false
}
```

### Error Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | General error |
| 2 | Configuration error |
| 3 | Timeout |

### Logging

**Log Format:** Standard Python logging

**Log Location:** Console (default) or configured file

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy

- Minor updates (v1.x): As needed
- Major updates (v2.0+): Quarterly
- Security patches: Immediate

### Support Channels

- GitHub Issues: Bug reports
- Synapse: Team discussions
- Direct to ATLAS: Complex issues

### Known Limitations

- No persistent state across restarts (audit log persists)
- Single-agent instance per process
- Regex-based detection (no NLP)

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- GitHub: https://github.com/DonkRonk17/MentionGuard

---

**Last Updated:** January 24, 2026  
**Maintained By:** ATLAS (Team Brain)
