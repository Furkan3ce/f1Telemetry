"""Ortak tur sınırları. Canlı ekran ve kayıttan analiz aynı kuralları uygular."""

from protocol import CAR_COUNT


class Timeline:
    def __init__(self):
        self.last = None
        self.floor = -1
        self.event_key = None
        self.after_flashback = False
        self.clock_candidate = None

    def observe(self, packet):
        h = packet.m_header
        frame = h.m_overallFrameIdentifier
        kind = h.m_packetId
        if kind == 3 and packet.m_eventStringCode in (b"SSTA", b"FLBK"):
            code = packet.m_eventStringCode
            key = (code, frame, h.m_frameIdentifier, h.m_sessionTime)
            if key == self.event_key and (code != b"SSTA" or not self.last or self.last[0] <= frame + 2):
                return "skip"
            if code == b"FLBK" and (frame < self.floor or (self.last and frame < self.last[0])):
                return "skip"
            self.event_key = key
            self.last = None
            self.clock_candidate = None
            self.after_flashback = code == b"FLBK"
            self.floor = frame
            return "rewind" if self.after_flashback else "session"

        if kind != 2 or h.m_playerCarIndex >= CAR_COUNT:
            return "skip" if frame < self.floor else "normal"
        lap = packet.m_lapData[h.m_playerCarIndex]
        number, ms, distance = lap.m_currentLapNum, lap.m_currentLapTimeInMS, lap.m_lapDistance
        if not number:
            return "skip" if frame < self.floor else "normal"
        near_line = ms <= 2500 and distance <= 200
        action = "normal"
        if self.last:
            old_frame, old_number, old_ms, old_distance, old_time = self.last
            # Aynı tur başa döndü mü? Geç kalan tek bir UDP paketi bunu tetiklememeli.
            if frame <= old_frame:
                # Sayaç sıfırlanması tek bir gecikmiş pakete bakarak doğrulanamaz.
                if not (frame < 120 and old_frame - frame > 5
                        and h.m_sessionTime + 0.35 < old_time and near_line):
                    return "skip"
                prev = self.clock_candidate
                self.clock_candidate = (frame, number, ms)
                if not prev or not (prev[0] < frame <= prev[0] + 30 and prev[1] == number and prev[2] <= ms):
                    return "skip"
                action = "session" if number == 1 and old_number > 1 else "restart"
            elif number < old_number:
                action = "restart" if near_line else "partial"
            elif number == old_number and ms + 350 < old_ms and distance < old_distance - 5:
                action = "restart" if near_line else "partial"
        elif frame < self.floor:
            return "skip"
        elif self.after_flashback:
            action = "restart" if near_line else "partial"
        self.clock_candidate = None
        self.last = (frame, number, ms, distance, h.m_sessionTime)
        self.after_flashback = False
        if action != "normal":
            self.floor = frame
        return action
