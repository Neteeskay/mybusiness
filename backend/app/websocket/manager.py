from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[channel].add(websocket)

    def disconnect(self, channel: str, websocket: WebSocket) -> None:
        self._connections[channel].discard(websocket)

    async def broadcast(self, channel: str, message: dict) -> None:
        to_remove: list[WebSocket] = []
        for connection in self._connections.get(channel, set()):
            try:
                await connection.send_json(message)
            except Exception:
                to_remove.append(connection)
        for connection in to_remove:
            self.disconnect(channel, connection)


def channel_event(event_id: str) -> str:
    return f"event:{event_id}"


def channel_participant(participant_id: str) -> str:
    return f"participant:{participant_id}"


def channel_leaderboard(event_id: str) -> str:
    return f"leaderboard:{event_id}"
