#!/usr/bin/env python3
"""
Comprehensive test suite for MentionGuard.

Tests cover:
- Core functionality (mention detection, acknowledgment)
- Edge cases (empty input, special characters, case sensitivity)
- Timeout handling and escalation
- Statistics and reporting
- Message processor integration
- Configuration options

Run: python test_mentionguard.py
"""

import unittest
import json
import tempfile
import time
import threading
from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import Mock, patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent))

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


class TestMentionGuardCore(unittest.TestCase):
    """Test core MentionGuard functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.log_path = Path(self.temp_dir) / "test_audit.json"
        self.guard = MentionGuard(
            "ATLAS",
            config={"timeout_seconds": 2, "enable_terminal_bell": False},
            audit_log_path=self.log_path
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_initialization(self):
        """Test MentionGuard initializes correctly."""
        self.assertEqual(self.guard.agent_name, "ATLAS")
        self.assertIn("ATLAS", self.guard.aliases)
        self.assertFalse(self.guard.state.is_paused)
        self.assertEqual(self.guard.state.total_mentions, 0)
    
    def test_initialization_with_aliases(self):
        """Test initialization with custom aliases."""
        guard = MentionGuard("ATLAS", aliases={"Atlas_Bot", "ATLAS_AI"})
        self.assertIn("ATLAS", guard.aliases)
        self.assertIn("ATLAS_BOT", guard.aliases)  # Uppercase
        self.assertIn("ATLAS_AI", guard.aliases)
        guard.shutdown()
    
    def test_agent_name_uppercase(self):
        """Test agent name is converted to uppercase."""
        guard = MentionGuard("atlas")
        self.assertEqual(guard.agent_name, "ATLAS")
        guard.shutdown()


class TestMentionDetection(unittest.TestCase):
    """Test @mention detection functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.guard = MentionGuard(
            "ATLAS",
            config={"enable_terminal_bell": False}
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_detect_direct_mention(self):
        """Test detecting direct @mention."""
        mentions = self.guard.detect_mentions("@ATLAS please review this")
        self.assertIn("@ATLAS", mentions)
    
    def test_detect_mention_case_insensitive(self):
        """Test case-insensitive mention detection."""
        mentions = self.guard.detect_mentions("@atlas please review")
        self.assertEqual(len(mentions), 1)
    
    def test_detect_mention_in_middle(self):
        """Test mention detection in middle of text."""
        mentions = self.guard.detect_mentions("Hey @ATLAS, can you help?")
        self.assertIn("@ATLAS", mentions)
    
    def test_detect_multiple_mentions(self):
        """Test detecting multiple mentions of same agent."""
        mentions = self.guard.detect_mentions("@ATLAS first, then @ATLAS again")
        self.assertEqual(len(mentions), 1)  # Deduplicated (same exact string)
    
    def test_no_mention_returns_empty(self):
        """Test no mention returns empty list."""
        mentions = self.guard.detect_mentions("This message has no mentions")
        self.assertEqual(mentions, [])
    
    def test_detect_all_mention(self):
        """Test detecting @all mention."""
        mentions = self.guard.detect_mentions("@all team meeting now")
        self.assertTrue(len(mentions) > 0)
    
    def test_detect_team_mention(self):
        """Test detecting @team mention."""
        mentions = self.guard.detect_mentions("@team standup time")
        self.assertTrue(len(mentions) > 0)
    
    def test_mentions_agent_true(self):
        """Test mentions_agent returns True when mentioned."""
        self.assertTrue(self.guard.mentions_agent("@ATLAS do this"))
    
    def test_mentions_agent_false(self):
        """Test mentions_agent returns False when not mentioned."""
        self.assertFalse(self.guard.mentions_agent("@CLIO do this"))
    
    def test_mention_at_start(self):
        """Test mention at start of message."""
        mentions = self.guard.detect_mentions("@ATLAS")
        self.assertIn("@ATLAS", mentions)
    
    def test_mention_at_end(self):
        """Test mention at end of message."""
        mentions = self.guard.detect_mentions("ping @ATLAS")
        self.assertIn("@ATLAS", mentions)
    
    def test_email_not_detected_as_mention(self):
        """Test email addresses are not detected as mentions."""
        # Email should not trigger because of word boundary
        mentions = self.guard.detect_mentions("email atlas@example.com")
        self.assertEqual(mentions, [])
    
    def test_partial_match_not_detected(self):
        """Test partial matches are not detected."""
        mentions = self.guard.detect_mentions("@ATLASXYZ is different")
        # Should not match @ATLAS due to word boundary
        self.assertEqual(mentions, [])


class TestMessageProcessing(unittest.TestCase):
    """Test message processing functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.log_path = Path(self.temp_dir) / "test_audit.json"
        self.guard = MentionGuard(
            "ATLAS",
            config={"timeout_seconds": 2, "enable_terminal_bell": False},
            audit_log_path=self.log_path
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_process_message_no_mention(self):
        """Test processing message without mention."""
        msg = Message("msg1", "FORGE", "General update for the team")
        result = self.guard.process_message(msg)
        self.assertTrue(result)  # Should proceed
        self.assertFalse(self.guard.state.is_paused)
    
    def test_process_message_with_mention(self):
        """Test processing message with mention."""
        msg = Message("msg1", "FORGE", "@ATLAS please review")
        result = self.guard.process_message(msg)
        self.assertFalse(result)  # Should block
        self.assertTrue(self.guard.state.is_paused)
        self.assertEqual(len(self.guard.state.pending_mentions), 1)
    
    def test_process_message_auto_acknowledge(self):
        """Test auto-acknowledge mode for testing."""
        msg = Message("msg1", "FORGE", "@ATLAS please review")
        result = self.guard.process_message(msg, auto_acknowledge=True)
        self.assertTrue(result)  # Should proceed after auto-ack
        self.assertFalse(self.guard.state.is_paused)
    
    def test_process_multiple_mentions_single_message(self):
        """Test message with multiple mention formats."""
        msg = Message("msg1", "FORGE", "@ATLAS and @all attention needed")
        result = self.guard.process_message(msg)
        self.assertFalse(result)
        # May create multiple events
        self.assertTrue(len(self.guard.state.pending_mentions) >= 1)
    
    def test_self_mention_auto_ack(self):
        """Test self-mentions with auto-ack enabled."""
        guard = MentionGuard(
            "ATLAS",
            config={"auto_ack_self_mentions": True, "enable_terminal_bell": False}
        )
        msg = Message("msg1", "ATLAS", "@ATLAS reminding myself")
        result = guard.process_message(msg)
        self.assertTrue(result)  # Should auto-proceed
        guard.shutdown()
    
    def test_self_mention_no_auto_ack(self):
        """Test self-mentions without auto-ack."""
        msg = Message("msg1", "ATLAS", "@ATLAS reminding myself")
        result = self.guard.process_message(msg)
        self.assertFalse(result)  # Should still require ack


class TestAcknowledgment(unittest.TestCase):
    """Test acknowledgment functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.log_path = Path(self.temp_dir) / "test_audit.json"
        self.guard = MentionGuard(
            "ATLAS",
            config={"timeout_seconds": 60, "enable_terminal_bell": False},
            audit_log_path=self.log_path
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_acknowledge_pending_mention(self):
        """Test acknowledging a pending mention."""
        msg = Message("msg1", "FORGE", "@ATLAS please review")
        self.guard.process_message(msg)
        
        event_id = self.guard.state.pending_mentions[0]
        result = self.guard.acknowledge(event_id, "Acknowledged!")
        
        self.assertTrue(result)
        self.assertEqual(len(self.guard.state.pending_mentions), 0)
        self.assertEqual(self.guard.state.acknowledged_count, 1)
        self.assertFalse(self.guard.state.is_paused)
    
    def test_acknowledge_nonexistent_event(self):
        """Test acknowledging nonexistent event."""
        result = self.guard.acknowledge("nonexistent_id")
        self.assertFalse(result)
    
    def test_acknowledge_already_acknowledged(self):
        """Test acknowledging already acknowledged event."""
        msg = Message("msg1", "FORGE", "@ATLAS please review")
        self.guard.process_message(msg)
        
        event_id = self.guard.state.pending_mentions[0]
        self.guard.acknowledge(event_id)
        result = self.guard.acknowledge(event_id)  # Second ack
        
        self.assertFalse(result)
    
    def test_acknowledge_all(self):
        """Test acknowledging all pending mentions."""
        # Create multiple pending mentions
        msg1 = Message("msg1", "FORGE", "@ATLAS first task")
        msg2 = Message("msg2", "CLIO", "@ATLAS second task")
        
        self.guard.process_message(msg1)
        self.guard.process_message(msg2)
        
        count = self.guard.acknowledge_all("ACK all")
        
        self.assertEqual(count, 2)
        self.assertEqual(len(self.guard.state.pending_mentions), 0)
        self.assertFalse(self.guard.state.is_paused)
    
    def test_acknowledge_message(self):
        """Test acknowledging mentions for specific message."""
        msg1 = Message("msg1", "FORGE", "@ATLAS first")
        msg2 = Message("msg2", "CLIO", "@ATLAS second")
        
        self.guard.process_message(msg1)
        self.guard.process_message(msg2)
        
        count = self.guard.acknowledge_message("msg1", "ACK msg1")
        
        self.assertEqual(count, 1)
        self.assertEqual(len(self.guard.state.pending_mentions), 1)
    
    def test_ack_callback_triggered(self):
        """Test acknowledgment callback is triggered."""
        callback_triggered = threading.Event()
        callback_event = [None]
        
        def on_ack(event):
            callback_event[0] = event
            callback_triggered.set()
        
        self.guard.on_acknowledge(on_ack)
        
        msg = Message("msg1", "FORGE", "@ATLAS test callback")
        self.guard.process_message(msg)
        
        event_id = self.guard.state.pending_mentions[0]
        self.guard.acknowledge(event_id, "Test ACK")
        
        callback_triggered.wait(timeout=1.0)
        self.assertTrue(callback_triggered.is_set())
        self.assertEqual(callback_event[0].status, AcknowledgmentStatus.ACKNOWLEDGED.value)


class TestTimeout(unittest.TestCase):
    """Test timeout functionality."""
    
    def test_timeout_triggers(self):
        """Test timeout triggers after configured time."""
        guard = MentionGuard(
            "ATLAS",
            config={
                "timeout_seconds": 1,
                "retry_count": 0,
                "enable_terminal_bell": False
            }
        )
        
        timeout_triggered = threading.Event()
        
        def on_timeout(event):
            timeout_triggered.set()
        
        guard.on_timeout(on_timeout)
        
        msg = Message("msg1", "FORGE", "@ATLAS urgent")
        guard.process_message(msg)
        
        # Wait for timeout
        timeout_triggered.wait(timeout=3.0)
        
        self.assertTrue(timeout_triggered.is_set())
        self.assertEqual(guard.state.missed_count, 1)
        
        guard.shutdown()
    
    def test_timeout_does_not_trigger_if_acked(self):
        """Test timeout does not trigger if acknowledged in time."""
        guard = MentionGuard(
            "ATLAS",
            config={
                "timeout_seconds": 5,
                "enable_terminal_bell": False
            }
        )
        
        timeout_triggered = threading.Event()
        
        def on_timeout(event):
            timeout_triggered.set()
        
        guard.on_timeout(on_timeout)
        
        msg = Message("msg1", "FORGE", "@ATLAS task")
        guard.process_message(msg)
        
        # Acknowledge immediately
        guard.acknowledge_all("Quick ACK")
        
        # Wait briefly
        time.sleep(0.5)
        
        self.assertFalse(timeout_triggered.is_set())
        self.assertEqual(guard.state.missed_count, 0)
        
        guard.shutdown()


class TestStatistics(unittest.TestCase):
    """Test statistics and reporting functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.guard = MentionGuard(
            "ATLAS",
            config={"timeout_seconds": 60, "enable_terminal_bell": False}
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_statistics_initial(self):
        """Test initial statistics values."""
        stats = self.guard.get_statistics()
        
        self.assertEqual(stats["agent"], "ATLAS")
        self.assertEqual(stats["total_mentions"], 0)
        self.assertEqual(stats["acknowledged"], 0)
        self.assertEqual(stats["missed"], 0)
        self.assertEqual(stats["pending"], 0)
        self.assertFalse(stats["is_paused"])
    
    def test_statistics_after_processing(self):
        """Test statistics after processing messages."""
        msg1 = Message("msg1", "FORGE", "@ATLAS first")
        msg2 = Message("msg2", "CLIO", "@ATLAS second")
        
        self.guard.process_message(msg1)
        self.guard.process_message(msg2)
        self.guard.acknowledge_all()
        
        stats = self.guard.get_statistics()
        
        self.assertEqual(stats["total_mentions"], 2)
        self.assertEqual(stats["acknowledged"], 2)
        self.assertEqual(stats["pending"], 0)
    
    def test_get_pending_mentions(self):
        """Test getting pending mention events."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg)
        
        pending = self.guard.get_pending_mentions()
        
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0].author, "FORGE")
    
    def test_generate_report_text(self):
        """Test generating text report."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg, auto_acknowledge=True)
        
        report = self.guard.generate_report("text")
        
        self.assertIn("ATLAS", report)
        self.assertIn("Total Mentions", report)
    
    def test_generate_report_json(self):
        """Test generating JSON report."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg, auto_acknowledge=True)
        
        report = self.guard.generate_report("json")
        data = json.loads(report)
        
        self.assertIn("statistics", data)
        self.assertIn("events", data)
    
    def test_generate_report_markdown(self):
        """Test generating Markdown report."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg, auto_acknowledge=True)
        
        report = self.guard.generate_report("markdown")
        
        self.assertIn("# MentionGuard Report", report)
        self.assertIn("| Metric | Value |", report)


class TestAuditLogging(unittest.TestCase):
    """Test audit logging functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.log_path = Path(self.temp_dir) / "test_audit.json"
        self.guard = MentionGuard(
            "ATLAS",
            config={"enable_terminal_bell": False},
            audit_log_path=self.log_path
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_audit_log_created(self):
        """Test audit log file is created."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg)
        
        time.sleep(0.1)  # Allow async write
        self.assertTrue(self.log_path.exists())
    
    def test_audit_log_contains_events(self):
        """Test audit log contains event data."""
        msg = Message("msg1", "FORGE", "@ATLAS test")
        self.guard.process_message(msg)
        self.guard.acknowledge_all()
        
        time.sleep(0.1)  # Allow async write
        
        with open(self.log_path, 'r') as f:
            data = json.load(f)
        
        self.assertIn("events", data)
        self.assertTrue(len(data["events"]) > 0)
        self.assertEqual(data["events"][0]["author"], "FORGE")


class TestMentionGuardProcessor(unittest.TestCase):
    """Test MentionGuardProcessor wrapper."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = MentionGuardProcessor(
            "ATLAS",
            config={"timeout_seconds": 2, "enable_terminal_bell": False}
        )
        
        # Register a protected handler
        @self.processor.protected
        def handle_message(msg):
            return f"Processed: {msg.content}"
        
        self.handle_message = handle_message
    
    def tearDown(self):
        """Clean up after tests."""
        self.processor.guard.shutdown()
    
    def test_process_no_mention(self):
        """Test processing message without mention."""
        msg = Message("msg1", "FORGE", "General message")
        result = self.processor.process(msg)
        
        self.assertEqual(result, "Processed: General message")
    
    def test_process_with_mention_timeout(self):
        """Test processing message with mention (timeout)."""
        msg = Message("msg1", "FORGE", "@ATLAS urgent")
        result = self.processor.process(msg, timeout=0.5)
        
        self.assertIsNone(result)  # Timeout, no ack
    
    def test_acknowledge_method(self):
        """Test explicit acknowledgment method."""
        msg = Message("msg1", "FORGE", "@ATLAS task")
        
        # Start processing in background
        def process_async():
            return self.processor.process(msg, timeout=5)
        
        thread = threading.Thread(target=process_async)
        thread.start()
        
        time.sleep(0.1)
        count = self.processor.acknowledge("Manual ACK")
        
        thread.join(timeout=2)
        self.assertEqual(count, 1)
    
    def test_no_handler_raises_error(self):
        """Test error when no handler is registered."""
        processor = MentionGuardProcessor("TEST")
        processor._protected_handler = None
        
        msg = Message("msg1", "FORGE", "test")
        
        with self.assertRaises(RuntimeError):
            processor.process(msg)
        
        processor.guard.shutdown()


class TestConfiguration(unittest.TestCase):
    """Test configuration options."""
    
    def test_default_config_values(self):
        """Test default configuration values."""
        self.assertEqual(DEFAULT_CONFIG["timeout_seconds"], 30)
        self.assertEqual(DEFAULT_CONFIG["retry_count"], 3)
        self.assertTrue(DEFAULT_CONFIG["expand_all_mentions"])
    
    def test_config_override(self):
        """Test configuration override."""
        guard = MentionGuard(
            "ATLAS",
            config={"timeout_seconds": 120, "retry_count": 5}
        )
        
        self.assertEqual(guard.config["timeout_seconds"], 120)
        self.assertEqual(guard.config["retry_count"], 5)
        
        guard.shutdown()
    
    def test_case_sensitive_config(self):
        """Test case-sensitive configuration."""
        guard = MentionGuard(
            "ATLAS",
            config={"case_sensitive": True}
        )
        
        # Should match exact case
        self.assertTrue(guard.mentions_agent("@ATLAS test"))
        # Should not match different case
        self.assertFalse(guard.mentions_agent("@atlas test"))
        
        guard.shutdown()


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.guard = MentionGuard(
            "ATLAS",
            config={"enable_terminal_bell": False}
        )
    
    def tearDown(self):
        """Clean up after tests."""
        self.guard.shutdown()
    
    def test_empty_message_content(self):
        """Test processing empty message content."""
        msg = Message("msg1", "FORGE", "")
        result = self.guard.process_message(msg)
        self.assertTrue(result)  # No mention in empty
    
    def test_whitespace_only_content(self):
        """Test processing whitespace-only content."""
        msg = Message("msg1", "FORGE", "   \n\t  ")
        result = self.guard.process_message(msg)
        self.assertTrue(result)
    
    def test_special_characters_in_content(self):
        """Test mentions with special characters around them."""
        test_cases = [
            "@ATLAS!",
            "@ATLAS?",
            "@ATLAS.",
            "@ATLAS,",
            "(@ATLAS)",
            "[@ATLAS]",
            "@ATLAS\n",
        ]
        
        for content in test_cases:
            mentions = self.guard.detect_mentions(content)
            self.assertTrue(len(mentions) > 0, f"Failed for: {content}")
    
    def test_unicode_content(self):
        """Test processing content with unicode."""
        msg = Message("msg1", "FORGE", "@ATLAS check this: \u2605 \u2764")
        result = self.guard.process_message(msg)
        self.assertFalse(result)  # Should detect mention
    
    def test_very_long_content(self):
        """Test processing very long message content."""
        content = "x" * 10000 + " @ATLAS " + "y" * 10000
        mentions = self.guard.detect_mentions(content)
        self.assertIn("@ATLAS", mentions)
    
    def test_multiple_agents_different_mentions(self):
        """Test mentions of different agents."""
        content = "@ATLAS @CLIO @FORGE please coordinate"
        mentions = self.guard.detect_mentions(content)
        
        # Should only find ATLAS mention (guard is for ATLAS)
        atlas_mentions = [m for m in mentions if "ATLAS" in m.upper()]
        self.assertTrue(len(atlas_mentions) > 0)
    
    def test_get_event_nonexistent(self):
        """Test getting nonexistent event."""
        event = self.guard.get_event("nonexistent")
        self.assertIsNone(event)
    
    def test_shutdown_idempotent(self):
        """Test shutdown can be called multiple times safely."""
        self.guard.shutdown()
        self.guard.shutdown()  # Should not raise


class TestTeamBrainAgents(unittest.TestCase):
    """Test Team Brain agent constants."""
    
    def test_team_brain_agents_defined(self):
        """Test Team Brain agents are defined."""
        self.assertIn("FORGE", TEAM_BRAIN_AGENTS)
        self.assertIn("ATLAS", TEAM_BRAIN_AGENTS)
        self.assertIn("CLIO", TEAM_BRAIN_AGENTS)
        self.assertIn("NEXUS", TEAM_BRAIN_AGENTS)
        self.assertIn("BOLT", TEAM_BRAIN_AGENTS)
        self.assertIn("LOGAN", TEAM_BRAIN_AGENTS)
    
    def test_group_mentions_defined(self):
        """Test group mentions are defined."""
        self.assertIn("@all", GROUP_MENTIONS)
        self.assertIn("@team", GROUP_MENTIONS)
        self.assertIn("@everyone", GROUP_MENTIONS)


class TestMessageDataClass(unittest.TestCase):
    """Test Message data class."""
    
    def test_message_creation(self):
        """Test creating a Message."""
        msg = Message("id1", "FORGE", "Hello world")
        
        self.assertEqual(msg.message_id, "id1")
        self.assertEqual(msg.author, "FORGE")
        self.assertEqual(msg.content, "Hello world")
        self.assertIsNotNone(msg.timestamp)
    
    def test_message_with_metadata(self):
        """Test Message with metadata."""
        msg = Message(
            "id1", "FORGE", "Hello",
            channel="general",
            metadata={"source": "BCH"}
        )
        
        self.assertEqual(msg.channel, "general")
        self.assertEqual(msg.metadata["source"], "BCH")


class TestMentionEventDataClass(unittest.TestCase):
    """Test MentionEvent data class."""
    
    def test_mention_event_to_dict(self):
        """Test MentionEvent serialization."""
        event = MentionEvent(
            event_id="evt1",
            timestamp="2026-01-24T12:00:00Z",
            message_id="msg1",
            author="FORGE",
            mentioned_agent="ATLAS",
            mention_text="@ATLAS",
            message_content="@ATLAS test"
        )
        
        d = event.to_dict()
        
        self.assertEqual(d["event_id"], "evt1")
        self.assertEqual(d["author"], "FORGE")
        self.assertEqual(d["status"], AcknowledgmentStatus.PENDING.value)


def run_tests():
    """Run all tests with nice output."""
    print("=" * 70)
    print("TESTING: MentionGuard v1.0")
    print("=" * 70)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        TestMentionGuardCore,
        TestMentionDetection,
        TestMessageProcessing,
        TestAcknowledgment,
        TestTimeout,
        TestStatistics,
        TestAuditLogging,
        TestMentionGuardProcessor,
        TestConfiguration,
        TestEdgeCases,
        TestTeamBrainAgents,
        TestMessageDataClass,
        TestMentionEventDataClass,
    ]
    
    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 70)
    print(f"RESULTS: {result.testsRun} tests")
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print(f"[OK] Passed: {passed}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
