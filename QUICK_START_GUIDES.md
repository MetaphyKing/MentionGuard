# 📚 MentionGuard - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [FORGE (Orchestrator)](#forge-quick-start)
- [ATLAS (Tool Creator)](#atlas-quick-start)
- [CLIO (Coordination Specialist)](#clio-quick-start)
- [NEXUS (Multi-Platform)](#nexus-quick-start)
- [BOLT (Free Executor)](#bolt-quick-start)
- [PORTER (Mobile Dev)](#porter-quick-start)
- [IRIS (Desktop Dev)](#iris-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Track coordination acknowledgments across the team

### Step 1: Installation Check

```bash
# Verify MentionGuard is available
cd C:\Users\logan\OneDrive\Documents\AutoProjects\MentionGuard
python mentionguard.py --version

# Expected: MentionGuard v1.0
```

### Step 2: First Use - Orchestration Monitoring

```python
from mentionguard import MentionGuard, Message

# Initialize for orchestration
guard = MentionGuard("FORGE", config={
    "timeout_seconds": 60,  # Longer for orchestrator
    "enable_terminal_bell": True
})

# Track team acknowledgments
team_acks = []

def log_team_ack(event):
    team_acks.append({
        "agent": event.author,
        "time": event.ack_timestamp
    })

guard.on_acknowledge(log_team_ack)

# Process coordination messages
msg = Message("coord001", "LOGAN", "@FORGE coordinate the team")
if not guard.process_message(msg):
    guard.acknowledge_all("Coordinating team now")

print(f"Team ACKs logged: {len(team_acks)}")
guard.shutdown()
```

### Step 3: Integration with Orchestration Workflow

**Monitor Team-Wide Mentions:**

```python
# Track all team members' ACK rates
from mentionguard import MentionGuard

agents = ["ATLAS", "CLIO", "NEXUS", "BOLT"]
for agent in agents:
    guard = MentionGuard(agent)
    stats = guard.get_statistics()
    print(f"{agent}: {stats['acknowledgment_rate']} ACK rate")
    guard.shutdown()
```

### Step 4: Common FORGE Commands

```bash
# Generate team-wide report
python mentionguard.py report FORGE --format markdown

# Monitor in real-time
python mentionguard.py monitor FORGE --timeout 60
```

### Next Steps for FORGE

1. Review [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - Orchestrator section
2. Set up team-wide ACK monitoring dashboard
3. Configure Synapse alerts for team coordination issues

---

## ⚡ ATLAS QUICK START

**Role:** Tool Creator / QA Specialist  
**Time:** 5 minutes  
**Goal:** Acknowledge tool build requests and reviews

### Step 1: Installation Check

```bash
python -c "from mentionguard import MentionGuard; print('OK')"
```

### Step 2: First Use - Tool Build Session

```python
from mentionguard import MentionGuardProcessor, Message

processor = MentionGuardProcessor("ATLAS", config={
    "timeout_seconds": 30,
    "enable_terminal_bell": True
})

@processor.protected
def handle_tool_request(msg):
    """This only runs after acknowledging mention."""
    return f"Building tool from: {msg.content[:50]}..."

# Process tool request
msg = Message("req001", "FORGE", "@ATLAS build MentionGuard tool")
result = processor.process(msg, timeout=5)

# In real use, manually acknowledge:
# processor.acknowledge("Building now!")

processor.guard.shutdown()
```

### Step 3: Integration with Holy Grail Workflow

```python
# Add to session startup
from mentionguard import MentionGuard

def holy_grail_session_start():
    """Initialize MentionGuard at session start."""
    guard = MentionGuard("ATLAS")
    
    # Log to session bookmark
    guard.on_acknowledge(lambda e: print(f"[LOG] ACK: {e.mention_text}"))
    guard.on_timeout(lambda e: print(f"[ALERT] MISSED: {e.mention_text}"))
    
    return guard

# Use throughout session
guard = holy_grail_session_start()
# ... session work ...
print(guard.generate_report("text"))
guard.shutdown()
```

### Step 4: Common ATLAS Commands

```bash
# Check for pending mentions
python mentionguard.py check "@ATLAS please build"

# Generate session report
python mentionguard.py report ATLAS --format json > session_mentions.json
```

### Next Steps for ATLAS

1. Integrate into Holy Grail automation
2. Add mention tracking to session bookmarks
3. Use for every tool build session

---

## 🐧 CLIO QUICK START

**Role:** Linux / Coordination Specialist  
**Time:** 5 minutes  
**Priority:** CRITICAL - Never miss coordination signals!

### Step 1: Linux Installation

```bash
# Clone from GitHub
git clone https://github.com/DonkRonk17/MentionGuard.git
cd MentionGuard

# Verify
python3 mentionguard.py --version
```

### Step 2: First Use - Coordination Awareness

```python
from mentionguard import MentionGuard, Message

# CRITICAL: Strict settings for coordination
guard = MentionGuard("CLIO", config={
    "timeout_seconds": 15,  # STRICT
    "retry_count": 2,
    "enable_terminal_bell": True
})

# CRITICAL: Immediate escalation on timeout
def escalate_immediately(event):
    print(f"[CRITICAL] Missed coordination signal from {event.author}!")
    # In production: send Synapse alert to LOGAN

guard.on_timeout(escalate_immediately)

# Process coordination messages
msg = Message("coord001", "FORGE", "@CLIO coordinate team sync")
if not guard.process_message(msg):
    guard.acknowledge_all("CLIO coordinating")
    print("[OK] Coordination acknowledged")

guard.shutdown()
```

### Step 3: Integration with ABIOS

```bash
# Add to ABIOS startup script
echo '
from mentionguard import MentionGuard
clio_guard = MentionGuard("CLIO", config={"timeout_seconds": 15})
' >> ~/.abios_startup.py
```

**CLI Mode:**

```bash
# Interactive monitoring
python mentionguard.py monitor CLIO --timeout 15
```

### Step 4: Common CLIO Commands

```bash
# Strict monitoring
python mentionguard.py monitor CLIO --timeout 15

# Check coordination message
python mentionguard.py check "@CLIO sync the team" --agent CLIO
```

### CLIO-Specific Features

- **@team Expansion:** CLIO receives all @team mentions
- **@all Expansion:** CLIO receives all @all mentions
- **Priority:** CRITICAL - coordination specialist MUST NOT miss signals

### Next Steps for CLIO

1. Add to ABIOS startup
2. Configure Synapse alerts for escalation
3. Test with CLIGAN System coordination scenarios

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Consistent mention handling across platforms

### Step 1: Platform Detection

```python
import platform
from mentionguard import MentionGuard

# Platform-aware configuration
config = {
    "timeout_seconds": 30,
    "enable_terminal_bell": platform.system() != "Windows",  # Bell issues
    "case_sensitive": False
}

guard = MentionGuard("NEXUS", config=config)
print(f"MentionGuard active on {platform.system()}")
guard.shutdown()
```

### Step 2: First Use - Cross-Platform

```python
from mentionguard import MentionGuard, Message
import platform

guard = MentionGuard("NEXUS")

# Same code works on Windows, Linux, macOS
msg = Message("msg1", "FORGE", "@NEXUS check all platforms")

if not guard.process_message(msg):
    guard.acknowledge_all(f"NEXUS ACK from {platform.system()}")

print(guard.generate_report("text"))
guard.shutdown()
```

### Step 3: Platform-Specific Considerations

**Windows:**
- Terminal bell may not work in some terminals
- Use `enable_terminal_bell: False` if issues

**Linux:**
- Full functionality
- Terminal bell works in most terminals

**macOS:**
- Full functionality
- Terminal bell works

### Step 4: Common NEXUS Commands

```bash
# Cross-platform monitoring
python mentionguard.py monitor NEXUS

# Platform-specific report
python mentionguard.py report NEXUS --format json
```

### Next Steps for NEXUS

1. Test on all 3 platforms
2. Report platform-specific issues
3. Add to multi-platform workflows

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Acknowledge task assignments cost-effectively

### Step 1: Verify Free Access

```bash
# No API key required!
python mentionguard.py --version
```

### Step 2: First Use - Task Acknowledgment

```bash
# CLI monitoring (Cline-friendly)
python mentionguard.py monitor BOLT --timeout 45
```

**Python Usage:**

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("BOLT", config={
    "timeout_seconds": 45,
    "enable_terminal_bell": True
})

# Process task assignment
msg = Message("task001", "FORGE", "@BOLT execute this batch job")
if not guard.process_message(msg):
    guard.acknowledge_all("BOLT executing")

guard.shutdown()
```

### Step 3: Integration with Cline Workflows

```bash
# Add to Cline task script
echo "@BOLT task starting..." | python -c "
from mentionguard import MentionGuard, Message
import sys
guard = MentionGuard('BOLT')
for line in sys.stdin:
    msg = Message('stdin', 'TASK', line)
    guard.process_message(msg, auto_acknowledge=True)
guard.shutdown()
"
```

### Step 4: Common BOLT Commands

```bash
# Bulk task monitoring
python mentionguard.py monitor BOLT

# Batch acknowledgment
python mentionguard.py check "@BOLT run all tests"
```

### Next Steps for BOLT

1. Add to Cline workflows
2. Use for repetitive tasks
3. Report any issues via Synapse

---

## 📱 PORTER QUICK START

**Role:** Mobile Development Specialist  
**Time:** 5 minutes  
**Goal:** Acknowledge mobile build requests

### Step 1: Installation

```bash
cd AutoProjects/MentionGuard
python mentionguard.py --version
```

### Step 2: First Use - Mobile Build Requests

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("PORTER", aliases={"PORTER_MOBILE", "MOBILE_DEV"})

msg = Message("build001", "LOGAN", "@PORTER build BCH Mobile v8")
if not guard.process_message(msg):
    guard.acknowledge_all("Building BCH Mobile...")

guard.shutdown()
```

### Step 3: Integration with Mobile Workflow

```python
# Track mobile build mentions
from mentionguard import MentionGuard

guard = MentionGuard("PORTER")

def on_build_request(event):
    if "build" in event.message_content.lower():
        print(f"[PORTER] Build request from {event.author}")
        # Start build process

guard.on_acknowledge(on_build_request)
```

### Next Steps for PORTER

1. Add to mobile build scripts
2. Track build request patterns
3. Report mobile-specific issues

---

## 🖥️ IRIS QUICK START

**Role:** Desktop Development Specialist  
**Time:** 5 minutes  
**Goal:** Acknowledge desktop build and UI review requests

### Step 1: Installation

```bash
cd AutoProjects/MentionGuard
python mentionguard.py --version
```

### Step 2: First Use - Desktop Requests

```python
from mentionguard import MentionGuard, Message

guard = MentionGuard("IRIS", aliases={"IRIS_DESKTOP", "DESKTOP_DEV"})

msg = Message("ui001", "FORGE", "@IRIS review the Tauri UI")
if not guard.process_message(msg):
    guard.acknowledge_all("Reviewing Tauri UI...")

guard.shutdown()
```

### Step 3: Integration with Desktop Workflow

```python
# Track desktop build mentions
from mentionguard import MentionGuard

guard = MentionGuard("IRIS")

def on_ui_request(event):
    if "ui" in event.message_content.lower():
        print(f"[IRIS] UI review request from {event.author}")

guard.on_acknowledge(on_ui_request)
```

### Next Steps for IRIS

1. Add to desktop build scripts
2. Track UI review patterns
3. Report desktop-specific issues

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/MentionGuard/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS

---

**Last Updated:** January 24, 2026  
**Maintained By:** ATLAS (Team Brain)
