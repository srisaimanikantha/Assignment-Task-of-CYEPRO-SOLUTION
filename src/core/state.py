import redis
import fakeredis
import json

class StateManager:
    def __init__(self, host='localhost', port=6379, db=0):
        try:
            r = redis.Redis(host=host, port=port, db=db, decode_responses=True)
            r.ping()
            self.client = r
            print("Connected to real Redis.")
        except redis.ConnectionError:
            print("Warning: Real Redis is unavailable. Falling back to FakeRedis for the demo.")
            self.client = fakeredis.FakeStrictRedis(decode_responses=True)


    def set_dedupe_key(self, user_id: str, dedupe_key: str, ttl: int = 86400) -> bool:
        """Atomic check-and-set for deduplication."""
        r_key = f"dedup:{user_id}:{dedupe_key}"
        # setnx returns 1 if key was set, 0 if it already exists
        return bool(self.client.setnx(r_key, 1)) and bool(self.client.expire(r_key, ttl))

    def get_recent_messages(self, user_id: str) -> list:
        """Fetch history of recent messages for the user."""
        r_key = f"history:{user_id}"
        messages = self.client.lrange(r_key, 0, 19)
        return messages

    def add_message_to_history(self, user_id: str, message: str, ttl: int = 86400):
        r_key = f"history:{user_id}"
        self.client.lpush(r_key, message)
        self.client.ltrim(r_key, 0, 19) # Keep only the last 20 messages
        self.client.expire(r_key, ttl)

    def is_fatigued(self, user_id: str, channel: str, max_hourly: int = 5) -> bool:
        """Check if user has exceeded their hourly limit."""
        r_key = f"rate:{user_id}:{channel}:hourly"
        current_count = self.client.get(r_key)
        if current_count and int(current_count) >= max_hourly:
            return True
        return False

    def increment_fatigue(self, user_id: str, channel: str, ttl: int = 3600):
        """Increment the hourly alert counter."""
        r_key = f"rate:{user_id}:{channel}:hourly"
        self.client.incr(r_key)
        if self.client.ttl(r_key) == -1:
            self.client.expire(r_key, ttl)

state = StateManager()
