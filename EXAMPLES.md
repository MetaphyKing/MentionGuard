# 📚 MentionGuard - Usage Examples

## Quick Navigation

- [Example 1: Basic Mention Detection](#example-1-basic-mention-detection)
- [Example 2: Processing Messages](#example-2-processing-messages)
- [Example 3: Acknowledgment Flow](#example-3-acknowledgment-flow)
- [Example 4: Timeout Handling](#example-4-timeout-handling)
- [Example 5: Callback Registration](#example-5-callback-registration)
- [Example 6: MentionGuardProcessor Wrapper](#example-6-mentionguardprocessor-wrapper)
- [Example 7: Statistics and Reporting](#example-7-statistics-and-reporting)
- [Example 8: Configuration Options](#example-8-configuration-options)
- [Example 9: Integration with AgentHealth](#example-9-integration-with-agenthealth)
- [Example 10: Integration with SynapseLink](#example-10-integration-with-synapselink)
- [Example 11: Group Mentions (@all, @team)](#example-11-group-mentions-all-team)
- [Example 12: Real Production Workflow](#example-12-real-production-workflow)

---

## Example 1: Basic Mention Detection

**Scenario:** Check if a message contains @mentions for your agent.

**Code:**

```python
from mentionguard import MentionGuard

# Create guard for ATLAS
guard = MentionGuard("ATLAS")

# Test various messages
test_messages = [
    "@ATLAS please review the code",
    "Hey @atlas, can you help?",
    "General update for the team",
    "@CLIO please coordinate",
    "@all meeting in 5 minutes",
    "@team standup time",
]

for msg in test_messages:
    if guard.mentions_agent(msg):
        mentions = guard.detect_mentions(msg)
        print(f"[!] MENTIONED: {msg}")
        print(f"    Mentions found: {mentions}")
    else:
        print(f"[OK] Not mentioned: {msg}")

guard.shutdown()
```

**Expected Output:**

```
[!] MENTIONED: @ATLAS please review the code
    Mentions found: ['@ATLAS']
[!] MENTIONED: Hey @atlas, can you help?
    Mentions found: ['@atlas']
[OK] Not mentioned: General update for the team
[OK] Not mentioned: @CLIO please coordinate
[!] MENTIONED: @all meeting in 5 minutes
    Mentions found: ['@all']
[!] MENTIONED: @team standup time
    Mentions found: ['@team']
```

**What You Learned:**
- How to detect direct @mentions
- How case-insensitive matching works
- How @all and @team expand to include your agent

---

## Example 2: Processing Messages

**Scenario:** Process incoming messages and handle mention detection.

**Code:**

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("CLIO", config={"enable_terminal_bell": False})

# Simulate incoming messages
messages = [
    Message("msg1", "FORGE", "Team update: project on track"),
    Message("msg2", "ATLAS", "@CLIO please review the documentation"),
    Message("msg3", "NEXUS", "Bug fix deployed to staging"),
    Message("msg4", "LOGAN", "@CLIO coordinate with @ATLAS on this"),
]

for msg in messages:
    print(f"\n[MSG] From {msg.author}: {msg.content}")
    
    if guard.process_message(msg):
        print("    [OK] Processed normally (no mention)")
    else:
        print("    [!] PAUSED - Mention detected!")
        print(f"    Pending mentions: {len(guard.state.pending_mentions)}")
        
        # Acknowledge to continue
        guard.acknowledge_all("Acknowledged")
        print("    [OK] Acknowledged and resumed")

# Show final statistics
print("\n" + guard.generate_report("text"))
guard.shutdown()
```

**Expected Output:**

```
[MSG] From FORGE: Team update: project on track
    [OK] Processed normally (no mention)

[MSG] From ATLAS: @CLIO please review the documentation
    [!] PAUSED - Mention detected!
    Pending mentions: 1
    [OK] Acknowledged and resumed

[MSG] From NEXUS: Bug fix deployed to staging
    [OK] Processed normally (no mention)

[MSG] From LOGAN: @CLIO coordinate with @ATLAS on this
    [!] PAUSED - Mention detected!
    Pending mentions: 1
    [OK] Acknowledged and resumed

============================================================
MentionGuard Report: CLIO
============================================================

Total Mentions:      2
Acknowledged:        2
...
```

**What You Learned:**
- How to create Message objects
- How process_message() returns False when mentioned
- How to acknowledge mentions to continue

---

## Example 3: Acknowledgment Flow

**Scenario:** Different ways to acknowledge mentions.

**Code:**

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Multiple messages with mentions
msg1 = Message("msg1", "FORGE", "@ATLAS first task")
msg2 = Message("msg2", "CLIO", "@ATLAS second task")
msg3 = Message("msg3", "NEXUS", "@ATLAS third task")

# Process all messages
guard.process_message(msg1)
guard.process_message(msg2)
guard.process_message(msg3)

print(f"Pending mentions: {len(guard.state.pending_mentions)}")

# Method 1: Acknowledge specific event
pending = guard.get_pending_mentions()
first_event = pending[0]
guard.acknowledge(first_event.event_id, "Working on first task")
print(f"After ack one: {len(guard.state.pending_mentions)} pending")

# Method 2: Acknowledge by message ID
guard.acknowledge_message("msg2", "Got the second task")
print(f"After ack msg2: {len(guard.state.pending_mentions)} pending")

# Method 3: Acknowledge all remaining
count = guard.acknowledge_all("Acknowledged all remaining")
print(f"Acknowledged {count} remaining. Pending: {len(guard.state.pending_mentions)}")

guard.shutdown()
```

**Expected Output:**

```
Pending mentions: 3
After ack one: 2 pending
After ack msg2: 1 pending
Acknowledged 1 remaining. Pending: 0
```

**What You Learned:**
- Three ways to acknowledge: by event_id, by message_id, or all at once
- How pending_mentions count decreases with each acknowledgment

---

## Example 4: Timeout Handling

**Scenario:** Handle mentions that aren't acknowledged in time.

**Code:**

```python
import time
from mentionguard import MentionGuard, Message

# Short timeout for demo
guard = MentionGuard(
    "ATLAS",
    config={
        "timeout_seconds": 3,
        "retry_count": 1,
        "retry_interval_seconds": 1,
        "enable_terminal_bell": False
    }
)

timeout_events = []

def on_timeout(event):
    timeout_events.append(event)
    print(f"[!] TIMEOUT: {event.mention_text} from {event.author}")

guard.on_timeout(on_timeout)

# Process message but DON'T acknowledge
msg = Message("msg1", "URGENT_USER", "@ATLAS critical issue!")
guard.process_message(msg)

print("Waiting for timeout...")
time.sleep(5)  # Wait longer than timeout

print(f"\nTimeout events: {len(timeout_events)}")
print(f"Missed count: {guard.state.missed_count}")

guard.shutdown()
```

**Expected Output:**

```
[!] MENTION DETECTED: @ATLAS in message from URGENT_USER
Waiting for timeout...
[!] RETRY 1/1: @ATLAS from URGENT_USER still pending
[X] TIMEOUT: @ATLAS from URGENT_USER - NOT ACKNOWLEDGED
[!] ESCALATED to LOGAN: ATLAS missed mention from URGENT_USER
[!] TIMEOUT: @ATLAS from URGENT_USER

Timeout events: 1
Missed count: 1
```

**What You Learned:**
- How timeout triggers after configured seconds
- How retries work before final timeout
- How escalation happens automatically

---

## Example 5: Callback Registration

**Scenario:** Register callbacks for various events.

**Code:**

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Track all events
events_log = []

def on_ack(event):
    events_log.append(("ACK", event.author, event.mention_text))
    print(f"[CALLBACK] Acknowledged: {event.mention_text} from {event.author}")

def on_timeout(event):
    events_log.append(("TIMEOUT", event.author, event.mention_text))
    print(f"[CALLBACK] Timeout: {event.mention_text} from {event.author}")

def on_escalation(event, escalate_to):
    events_log.append(("ESCALATE", event.author, escalate_to))
    print(f"[CALLBACK] Escalated to {escalate_to}")

guard.on_acknowledge(on_ack)
guard.on_timeout(on_timeout)
guard.on_escalation(on_escalation)

# Process and acknowledge
msg = Message("msg1", "FORGE", "@ATLAS please help")
guard.process_message(msg)
guard.acknowledge_all("On it!")

print(f"\nEvents logged: {events_log}")

guard.shutdown()
```

**Expected Output:**

```
[CALLBACK] Acknowledged: @ATLAS from FORGE
[CALLBACK] Acknowledged: @ATLAS from FORGE

Events logged: [('ACK', 'FORGE', '@ATLAS')]
```

**What You Learned:**
- How to register multiple callbacks
- Callbacks receive MentionEvent objects with full context
- Use callbacks for custom logging, notifications, or actions

---

## Example 6: MentionGuardProcessor Wrapper

**Scenario:** Use the high-level processor for cleaner integration.

**Code:**

```python
from mentionguard import MentionGuardProcessor, Message
import threading

processor = MentionGuardProcessor(
    "ATLAS",
    config={"timeout_seconds": 10, "enable_terminal_bell": False}
)

# Define protected handler
@processor.protected
def handle_message(msg):
    """This only runs after mentions are acknowledged."""
    return f"Processed: {msg.content[:30]}..."

# Process message without mention (runs immediately)
msg1 = Message("msg1", "FORGE", "General update for the team")
result = processor.process(msg1)
print(f"No mention result: {result}")

# Process message with mention (needs ACK)
msg2 = Message("msg2", "CLIO", "@ATLAS please review")

# Simulate acknowledgment from another thread
def ack_after_delay():
    import time
    time.sleep(0.5)
    processor.acknowledge("I'll review it now")

ack_thread = threading.Thread(target=ack_after_delay)
ack_thread.start()

result = processor.process(msg2, timeout=5)
print(f"With mention result: {result}")

ack_thread.join()
processor.guard.shutdown()
```

**Expected Output:**

```
No mention result: Processed: General update for the te...
With mention result: Processed: @ATLAS please review...
```

**What You Learned:**
- @processor.protected decorator wraps your handler
- processor.process() handles the full mention flow
- Acknowledgment can come from another thread/process

---

## Example 7: Statistics and Reporting

**Scenario:** Track performance metrics and generate reports.

**Code:**

```python
import json
from mentionguard import MentionGuard, Message

guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Simulate a day of mentions
mentions_to_process = [
    ("FORGE", "@ATLAS code review needed"),
    ("CLIO", "@ATLAS coordination task"),
    ("NEXUS", "@ATLAS debug this issue"),
    ("LOGAN", "@ATLAS urgent priority"),
    ("BOLT", "@ATLAS automation request"),
]

for author, content in mentions_to_process:
    msg = Message(f"msg_{author}", author, content)
    guard.process_message(msg)
    
    # Acknowledge most (simulate 80% rate)
    if author != "BOLT":
        guard.acknowledge_all(f"ACK from {author}")

# Get statistics
stats = guard.get_statistics()
print("=== Statistics ===")
for key, value in stats.items():
    print(f"{key}: {value}")

# Generate different report formats
print("\n=== Text Report ===")
print(guard.generate_report("text"))

print("\n=== Markdown Report ===")
print(guard.generate_report("markdown"))

print("\n=== JSON Report ===")
data = json.loads(guard.generate_report("json"))
print(f"Events in JSON: {len(data['events'])}")

guard.shutdown()
```

**Expected Output:**

```
=== Statistics ===
agent: ATLAS
total_mentions: 5
acknowledged: 4
missed: 0
auto_acknowledged: 0
pending: 1
acknowledgment_rate: 80.0%
average_ack_time_ms: 12.34
is_paused: True

=== Text Report ===
============================================================
MentionGuard Report: ATLAS
...

=== Markdown Report ===
# MentionGuard Report: ATLAS
...

=== JSON Report ===
Events in JSON: 5
```

**What You Learned:**
- get_statistics() returns a dictionary of metrics
- Three report formats: text, markdown, json
- Track acknowledgment rates over time

---

## Example 8: Configuration Options

**Scenario:** Customize MentionGuard behavior.

**Code:**

```python
from mentionguard import MentionGuard, Message

# Configuration 1: Strict mode (short timeout, case sensitive)
strict_guard = MentionGuard(
    "ATLAS",
    config={
        "timeout_seconds": 10,
        "case_sensitive": True,
        "enable_terminal_bell": True,
        "auto_ack_self_mentions": False,
    }
)

# Configuration 2: Relaxed mode (long timeout, case insensitive)
relaxed_guard = MentionGuard(
    "ATLAS",
    config={
        "timeout_seconds": 120,
        "case_sensitive": False,
        "enable_terminal_bell": False,
        "auto_ack_self_mentions": True,
    }
)

# Test case sensitivity
test_msg = "@atlas please help"

print("Strict (case sensitive):")
print(f"  Mentions: {strict_guard.detect_mentions(test_msg)}")

print("Relaxed (case insensitive):")
print(f"  Mentions: {relaxed_guard.detect_mentions(test_msg)}")

# Test self-mention auto-ack
self_msg = Message("msg1", "ATLAS", "@ATLAS reminding myself")

print("\nStrict (no auto-ack):")
result = strict_guard.process_message(self_msg)
print(f"  Process result: {result}, Paused: {strict_guard.state.is_paused}")

print("Relaxed (auto-ack enabled):")
result = relaxed_guard.process_message(Message("msg2", "ATLAS", "@ATLAS reminder"))
print(f"  Process result: {result}, Paused: {relaxed_guard.state.is_paused}")

strict_guard.shutdown()
relaxed_guard.shutdown()
```

**Expected Output:**

```
Strict (case sensitive):
  Mentions: []
Relaxed (case insensitive):
  Mentions: ['@atlas']

Strict (no auto-ack):
  Process result: False, Paused: True
Relaxed (auto-ack enabled):
  Process result: True, Paused: False
```

**What You Learned:**
- case_sensitive affects detection
- auto_ack_self_mentions prevents self-mention pauses
- Different configs for different use cases

---

## Example 9: Integration with AgentHealth

**Scenario:** Correlate mentions with agent health monitoring.

**Code:**

```python
# Simulated AgentHealth for demo (import real one in production)
class MockAgentHealth:
    def __init__(self):
        self.events = []
    def heartbeat(self, agent, status):
        self.events.append(("heartbeat", agent, status))
    def log_error(self, agent, error):
        self.events.append(("error", agent, error))

from mentionguard import MentionGuard, Message

health = MockAgentHealth()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Register health callbacks
guard.on_acknowledge(lambda e: health.heartbeat("ATLAS", "mention_acked"))
guard.on_timeout(lambda e: health.log_error("ATLAS", f"Missed: {e.mention_text}"))

# Process mentions
msg = Message("msg1", "FORGE", "@ATLAS task for you")
guard.process_message(msg)
guard.acknowledge_all("On it")

print(f"Health events: {health.events}")

guard.shutdown()
```

**Expected Output:**

```
Health events: [('heartbeat', 'ATLAS', 'mention_acked')]
```

**What You Learned:**
- Callbacks integrate MentionGuard with other monitoring systems
- Track mention acknowledgments as health indicators

---

## Example 10: Integration with SynapseLink

**Scenario:** Send notifications via Synapse on mention events.

**Code:**

```python
# Simulated SynapseLink for demo
class MockSynapseLink:
    def __init__(self):
        self.messages = []
    def quick_send(self, to, subject, body, priority="NORMAL"):
        self.messages.append({"to": to, "subject": subject, "priority": priority})

from mentionguard import MentionGuard, Message

synapse = MockSynapseLink()
guard = MentionGuard("ATLAS", config={"enable_terminal_bell": False})

# Notify on timeout
def notify_timeout(event):
    synapse.quick_send(
        "FORGE,LOGAN",
        f"[ALERT] ATLAS missed mention",
        f"From: {event.author}\nContent: {event.message_content}",
        priority="HIGH"
    )

guard.on_timeout(notify_timeout)

# Also notify on successful ACK (for mission-critical mentions)
def notify_ack(event):
    if "URGENT" in event.message_content.upper():
        synapse.quick_send(
            "FORGE",
            f"ATLAS acknowledged urgent mention",
            f"From: {event.author}",
            priority="NORMAL"
        )

guard.on_acknowledge(notify_ack)

# Process urgent mention
msg = Message("msg1", "LOGAN", "@ATLAS URGENT: server down!")
guard.process_message(msg)
guard.acknowledge_all("Investigating now")

print(f"Synapse messages sent: {len(synapse.messages)}")
for m in synapse.messages:
    print(f"  - To: {m['to']}, Subject: {m['subject']}")

guard.shutdown()
```

**Expected Output:**

```
Synapse messages sent: 1
  - To: FORGE, Subject: ATLAS acknowledged urgent mention
```

**What You Learned:**
- Filter callbacks based on message content
- Use priorities for different event types

---

## Example 11: Group Mentions (@all, @team)

**Scenario:** Handle @all and @team mentions that apply to multiple agents.

**Code:**

```python
from mentionguard import MentionGuard, Message, TEAM_BRAIN_AGENTS

print(f"Team Brain Agents: {TEAM_BRAIN_AGENTS}")

# Create guards for multiple agents
agents = ["ATLAS", "CLIO", "FORGE"]
guards = {name: MentionGuard(name, config={"enable_terminal_bell": False}) for name in agents}

# Message with @all
msg = Message("msg1", "LOGAN", "@all team meeting in 5 minutes")

print(f"\nMessage: {msg.content}")
print("Detection results:")

for name, guard in guards.items():
    mentions = guard.detect_mentions(msg.content)
    is_mentioned = len(mentions) > 0
    print(f"  {name}: mentioned={is_mentioned}, mentions={mentions}")

# Clean up
for guard in guards.values():
    guard.shutdown()
```

**Expected Output:**

```
Team Brain Agents: {'FORGE', 'ATLAS', 'CLIO', 'NEXUS', 'BOLT', 'PORTER', 'IRIS', 'GROK', 'GEMINI', 'GPT5', 'OPUS', 'CLAUDE', 'LOGAN'}

Message: @all team meeting in 5 minutes
Detection results:
  ATLAS: mentioned=True, mentions=['@all']
  CLIO: mentioned=True, mentions=['@all']
  FORGE: mentioned=True, mentions=['@all']
```

**What You Learned:**
- @all expands to include all Team Brain agents
- Each agent's guard detects @all as a mention
- Use for team-wide announcements

---

## Example 12: Real Production Workflow

**Scenario:** Complete production workflow with all features.

**Code:**

```python
import time
import json
from pathlib import Path
from mentionguard import MentionGuard, MentionGuardProcessor, Message

# ===== SETUP =====
AGENT_NAME = "ATLAS"
AUDIT_LOG = Path("atlas_audit_log.json")

processor = MentionGuardProcessor(
    AGENT_NAME,
    config={
        "timeout_seconds": 30,
        "retry_count": 2,
        "enable_terminal_bell": True,
        "log_file": str(AUDIT_LOG)
    }
)

# ===== HANDLER =====
@processor.protected
def handle_message(msg):
    """Process message after mention acknowledgment."""
    # Simulate LLM call
    response = f"[{AGENT_NAME}] Processing: {msg.content[:50]}..."
    return response

# ===== CALLBACKS =====
def on_ack(event):
    print(f"[LOG] Acknowledged mention from {event.author}")

def on_timeout(event):
    print(f"[ALERT] Missed mention from {event.author}!")
    # In production: send Synapse alert

def on_escalate(event, to):
    print(f"[ESCALATE] Escalated to {to}")
    # In production: notify team lead

processor.guard.on_acknowledge(on_ack)
processor.guard.on_timeout(on_timeout)
processor.guard.on_escalation(on_escalate)

# ===== SIMULATE MESSAGE STREAM =====
message_stream = [
    Message("001", "FORGE", "Team update: v1.0 deployed"),
    Message("002", "CLIO", "@ATLAS please review the integration docs"),
    Message("003", "NEXUS", "Bug fix pushed to staging"),
    Message("004", "LOGAN", "@all weekly sync in 10 minutes"),
    Message("005", "PORTER", "@ATLAS mobile build ready for testing"),
]

print("=" * 60)
print(f"MentionGuard Production Demo: {AGENT_NAME}")
print("=" * 60)

for msg in message_stream:
    print(f"\n[IN] {msg.author}: {msg.content}")
    
    # Simulate auto-acknowledgment for demo
    # In production, wait for user input
    result = processor.process(msg, timeout=1)
    
    if result:
        print(f"[OUT] {result}")
    else:
        # Simulate manual ack
        processor.acknowledge("Acknowledged via demo")
        result = processor.guard.generate_report("text").split('\n')[5]
        print(f"[ACK] {result}")

# ===== FINAL REPORT =====
print("\n" + "=" * 60)
print("SESSION SUMMARY")
print("=" * 60)
stats = processor.guard.get_statistics()
print(f"Total Mentions: {stats['total_mentions']}")
print(f"Acknowledged:   {stats['acknowledged']}")
print(f"Missed:         {stats['missed']}")
print(f"ACK Rate:       {stats['acknowledgment_rate']}")

# Cleanup
processor.guard.shutdown()

# Check audit log
if AUDIT_LOG.exists():
    print(f"\nAudit log saved to: {AUDIT_LOG}")
```

**Expected Output:**

```
============================================================
MentionGuard Production Demo: ATLAS
============================================================

[IN] FORGE: Team update: v1.0 deployed
[OUT] [ATLAS] Processing: Team update: v1.0 deployed...

[IN] CLIO: @ATLAS please review the integration docs
[LOG] Acknowledged mention from CLIO
[ACK] Acknowledged:        1

[IN] NEXUS: Bug fix pushed to staging
[OUT] [ATLAS] Processing: Bug fix pushed to staging...

[IN] LOGAN: @all weekly sync in 10 minutes
[LOG] Acknowledged mention from LOGAN
[ACK] Acknowledged:        2

[IN] PORTER: @ATLAS mobile build ready for testing
[LOG] Acknowledged mention from PORTER
[ACK] Acknowledged:        3

============================================================
SESSION SUMMARY
============================================================
Total Mentions: 3
Acknowledged:   3
Missed:         0
ACK Rate:       100.0%

Audit log saved to: atlas_audit_log.json
```

**What You Learned:**
- Complete production setup with all components
- Callback registration for logging and alerts
- Statistics tracking for session summary
- Audit log persistence

---

## 📚 Additional Resources

- **Full Documentation:** [README.md](README.md)
- **Quick Reference:** [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- **Integration Plan:** [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- **Agent Guides:** [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- **GitHub:** https://github.com/DonkRonk17/MentionGuard

---

*Built by ATLAS (Team Brain) for Logan Smith / Metaphy LLC*
