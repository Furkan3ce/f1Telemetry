"""Verify a clean restart after a driver abandons a lap."""

import unittest

from analyze import Run
from layouts import Flashback
from protocol import decode
from send_demo import PLAYER, demo_groups, event
from session_state import SessionState


class RestartTest(unittest.TestCase):
    def setUp(self):
        self.run = Run()
        self.state = SessionState()
        self.groups = list(demo_groups())

    def send(self, raw):
        packet = decode(raw)
        self.run.consume(packet)
        self.state.accept(packet, packet.m_header.m_overallFrameIdentifier / 20)

    def first_attempt(self):
        for group in self.groups[:201]:
            for raw in group:
                packet = decode(raw)
                if packet.m_header.m_packetId == 2 and packet.m_header.m_frameIdentifier == 195:
                    packet.m_lapData[PLAYER].m_currentLapInvalid = 1
                self.send(bytes(packet))
        self.assertTrue(self.run.laps[2].invalid)

    def retry(self, reverse=False):
        for group in self.groups[161:]:
            for raw in reversed(group) if reverse else group:
                packet = decode(raw)
                packet.m_header.m_overallFrameIdentifier += 41
                self.send(bytes(packet))
        lap = self.run.laps[2]
        self.assertEqual(len(lap.points), 160)
        self.assertEqual(lap.points[0].distance, 0)
        self.assertEqual(lap.issue(3500), "")
        self.assertEqual(self.run.laps[1].time_ms, 80000)
        self.assertEqual(lap.time_ms, 81600)
        self.assertEqual(self.state.partial_lap, None)

    def test_same_lap_without_event(self):
        self.first_attempt()
        self.retry(reverse=True)

    def test_flashback_to_line(self):
        self.first_attempt()
        self.send(event(201, 100, "FLBK", Flashback(161, 80)))
        # The delayed lap and throttle packets belong to the previous attempt.
        for raw in self.groups[195]:
            self.send(raw)
        self.assertIsNone(self.state.sample)
        self.retry()

    def test_partial_flashback_is_not_a_clean_lap(self):
        self.first_attempt()
        self.send(event(201, 100, "FLBK", Flashback(177, 88)))
        for group in self.groups[177:]:
            for raw in group:
                packet = decode(raw)
                packet.m_header.m_overallFrameIdentifier += 25
                self.send(bytes(packet))
        self.assertEqual(self.run.laps[2].issue(3500), "Mid-lap rewind")
        self.assertEqual(self.state.partial_lap, 2)
        self.assertFalse(self.run.laps[1].issue(3500))

    def test_restart_session_reusing_uid(self):
        self.first_attempt()
        self.send(event(1, 0.01, "SSTA"))
        for raw in self.groups[1]:
            self.send(raw)
        self.assertEqual(list(self.run.laps), [1])
        self.assertEqual(len(self.run.laps[1].points), 1)
        self.assertIsNotNone(self.state.sample)

    def test_late_lap_does_not_reset(self):
        self.first_attempt()
        before = self.state.epoch
        for raw in self.groups[161]:
            self.send(raw)
        self.assertEqual(self.state.epoch, before)
        self.assertEqual(len(self.run.laps[2].points), 40)
        self.assertTrue(self.run.laps[2].invalid)

    def test_single_delayed_packet_near_origin(self):
        self.first_attempt()
        for raw in self.groups[1]:
            self.send(raw)
        self.assertEqual(len(self.run.laps[2].points), 40)
        self.assertTrue(self.run.laps[2].invalid)

    def test_overall_counter_restarts_without_event(self):
        self.first_attempt()
        for group in self.groups[1:11]:
            for raw in group:
                self.send(raw)
        self.assertEqual(list(self.run.laps), [1])
        self.assertEqual(len(self.run.laps[1].points), 9)
        self.assertIsNotNone(self.state.sample)

    def test_session_start_at_exact_same_frame(self):
        self.first_attempt()
        self.send(event(0, 0, "SSTA"))
        self.assertFalse(self.run.laps)
        self.assertIsNone(self.state.sample)
