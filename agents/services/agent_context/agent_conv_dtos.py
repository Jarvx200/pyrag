from ninja import Schema, Field
from dataclasses import dataclass
from agents.models import MessageSender


class Message(Schema):
    id: int
    sender: MessageSender
    content: str

    @classmethod
    def from_str(cls, s_msg):
        if not s_msg:
            raise ValueError("s_msg is None")

        b_id, m_sender, m_content = s_msg.split(':', 2)
        return cls(id=int(b_id), sender=MessageSender(m_sender), content=m_content)

    def __str__(self) -> str:
        return f"{self.id}:{self.sender}:{self.content}\n"

