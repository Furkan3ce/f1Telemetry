"""Assemble the current player state from packets arriving at different rates."""

from collections import Counter

from protocol import CAR_COUNT, PACKETS, event_details, player_sample
from timeline import Timeline

# Expire each channel independently based on its update interval in seconds.
FRESHNESS = {0: 1, 1: 3, 2: 1, 6: 1, 7: 1, 10: 2, 11: 5, 12: 5, 13: 1}


class SessionState:
    def __init__(self):
        self.counts = Counter()
        self.rejected = 0
        self.last_error = ""
        self.last_error_at = -10
        self.latest = {}
        self.player = None
        self.uid = None
        self.previous_uid = None
        self.sample = None
        self.event = ""
        self.timeline = Timeline()
        self.action = "normal"
        self.epoch = 0
        self.partial_lap = None

    def reject(self, error, now):
        self.rejected += 1
        self.last_error = str(error)
        self.last_error_at = now

    def accept(self, packet, now):
        header = packet.m_header
        kind = header.m_packetId
        index = header.m_playerCarIndex
        changed = header.m_sessionUID != self.uid
        if changed and header.m_sessionUID == self.previous_uid:
            return False
        if changed or index != self.player:
            if changed:
                self.previous_uid = self.uid
            self.latest.clear()
            self.sample = None
            self.uid, self.player = header.m_sessionUID, index
            self.event = ""
            self.timeline = Timeline()
            self.epoch += 1
            self.partial_lap = None

        self.action = action = self.timeline.observe(packet)
        if action == "skip":
            return False
        if action != "normal":
            self.epoch += 1
            self.latest = {k: item for k, item in self.latest.items()
                           if (k in (1, 4, 5) and action != "session") or
                           (action in ("restart", "partial") and k != 3
                            and item[1].m_header.m_overallFrameIdentifier == header.m_overallFrameIdentifier
                            and item[1].m_header.m_sessionTime == header.m_sessionTime)}
            if 6 not in self.latest:
                self.sample = None
            self.partial_lap = None
            if action in ("restart", "partial"):
                self.event = "Lap restarted" if action == "restart" else "Mid-lap rewind"
                if action == "partial":
                    self.partial_lap = packet.m_lapData[index].m_currentLapNum

        if kind == 3:
            code, label, _ = event_details(packet)
            if code != "BUTN":
                self.event = f"{code} · {label}"

        if kind == 6:
            sample = player_sample(packet) if index < CAR_COUNT else None
        self.counts[kind] += 1
        # History and tyre sets cycle through other cars too.
        if kind in (11, 12) and packet.m_carIdx != index:
            return False
        if kind in self.latest:
            previous = self.latest[kind][1].m_header.m_overallFrameIdentifier
            if header.m_overallFrameIdentifier < previous and kind != 3:
                return False
        if kind == 6:
            self.sample = sample
        self.latest[kind] = (now, packet)
        return True

    def get(self, kind, now):
        if kind not in self.latest:
            return None
        received_at, packet = self.latest[kind]
        if kind in FRESHNESS and now - received_at >= FRESHNESS[kind]:
            return None
        return packet

    def summary(self):
        return (f"{len(self.counts)}/{len(PACKETS)} types | {sum(self.counts.values())} packets"
                f" | Rejected {self.rejected}")
