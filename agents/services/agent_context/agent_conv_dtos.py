from ninja import Schema, Field
from dataclasses import dataclass
from agents.models import MessageSender


class Message(Schema):
    conv_order: int
    sender: MessageSender
    content: str

    @classmethod
    def from_str(cls, s_msg):
        if not s_msg:
            raise ValueError("s_msg is None")

        conv_order, m_sender, m_content = s_msg.split(':', 2)
        return cls(conv_order=int(conv_order), sender=MessageSender(m_sender), content=m_content)

    def __str__(self) -> str:
        return f"{self.conv_order}:{self.sender}:{self.content}\n"

