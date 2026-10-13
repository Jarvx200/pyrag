import pytest
import asyncio
from redis.asyncio import Redis
from collections.abc import AsyncGenerator 
from rag.models import MessageSender
from rag.services.agent_context.agent_contex import *
import os





@pytest.fixture
async def setup_redis()->AsyncGenerator[Redis, None]:
    rclient = Redis(host=os.environ.get("REDIS_HOST", "localhost"),
                      port=int(os.environ.get("REDIS_PORT", 6379)),
                      decode_responses=True
                    )

    yield rclient

    await rclient.aclose()


@pytest.mark.asyncio
async def test_use_store(setup_redis: Redis):
    context : IAgentContext = AgentRedisContext(setup_redis, 1, 1)
    await context.add(Message(id=1, content="Hello world", sender=MessageSender.USER))
    data = await context.get_all()
    print("--------")
    print(data)
    print("--------")





