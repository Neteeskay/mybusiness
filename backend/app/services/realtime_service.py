import json

from redis.asyncio import Redis

from app.db.redis import get_redis
from app.websocket import manager
from app.websocket.manager import channel_event, channel_leaderboard, channel_participant


class RealtimeService:
    def __init__(self):
        self.redis: Redis = get_redis()

    async def publish_vote_update(
        self,
        event_id: str,
        participant_id: str,
        total_votes: int,
        free_votes: int,
        paid_votes: int,
    ) -> None:
        payload = {
            "type": "vote_update",
            "event_id": event_id,
            "participant_id": participant_id,
            "total_votes": total_votes,
            "free_votes": free_votes,
            "paid_votes": paid_votes,
        }
        await self.redis.publish(channel_event(event_id), json.dumps(payload))
        await self.redis.publish(channel_participant(participant_id), json.dumps(payload))
        await self.redis.publish(channel_leaderboard(event_id), json.dumps(payload))

    async def handle_pubsub_message(self, channel: str, message: dict) -> None:
        await manager.broadcast(channel, message)
