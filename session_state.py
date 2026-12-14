"""Farklı hızlarda gelen paketlerden oyuncunun güncel durumunu kur."""

from collections import Counter

from protocol import CAR_COUNT, PACKETS, event_details, player_sample

# Saniye. Değişik sıklıklarda yayınlanan kanalları bağımsız olarak eskit.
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
            return
        if changed or index != self.player:
            if changed:
                self.previous_uid = self.uid
            self.latest.clear()
            self.sample = None
            self.uid, self.player = header.m_sessionUID, index
            self.event = ""

        if kind == 3:
            code, label, _ = event_details(packet)
            if code in ("FLBK", "SSTA"):
                self.latest.clear()
                self.sample = None
            if code != "BUTN":
                self.event = f"{code} · {label}"

        if kind == 6:
            sample = player_sample(packet) if index < CAR_COUNT else None
        self.counts[kind] += 1
        # Geçmiş ve setler sırayla başka araçlar için de gelir.
        if kind in (11, 12) and packet.m_carIdx != index:
            return
        if kind in self.latest:
            previous = self.latest[kind][1].m_header.m_overallFrameIdentifier
            if header.m_overallFrameIdentifier < previous and kind != 3:
                return
        if kind == 6:
            self.sample = sample
        self.latest[kind] = (now, packet)

    def get(self, kind, now):
        if kind not in self.latest:
            return None
        received_at, packet = self.latest[kind]
        if kind in FRESHNESS and now - received_at >= FRESHNESS[kind]:
            return None
        return packet

    def summary(self):
        return (f"{len(self.counts)}/{len(PACKETS)} tür | {sum(self.counts.values())} paket"
                f" | Reddedilen {self.rejected}")
