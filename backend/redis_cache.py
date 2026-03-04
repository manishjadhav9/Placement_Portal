import redis
import os
import json

redis_client = redis.Redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))

def cache_get(key):
    try:
        data = redis_client.get(key)
        if data:
            return json.loads(data)
    except:
        return None
    return None

def cache_set(key, value, ex=60):
    try:
        redis_client.set(key, json.dumps(value), ex=ex)
    except:
        pass
