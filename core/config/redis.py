from redis.asyncio import Redis, ConnectionPool
import os

cpool : ConnectionPool = ConnectionPool(host=os.environ.get("REDIS_HOST", "localhost"),
                      port=int(os.environ.get("REDIS_PORT", 6379)),
                      decode_responses=True
           )
__redis = None

def get_redis()->Redis:
    global __redis
    if not __redis:
        __redis = Redis.from_pool(cpool)
    return __redis