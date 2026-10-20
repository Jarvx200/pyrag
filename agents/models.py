from typing import Any
from cryptography import fernet
from django.utils import timezone

from django.db import models
from tenant_api.models import Company
from core import settings
from typing import Optional


class EncryptedCharField(models.CharField):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if not getattr(settings, "FIELD_ENCRYPTION_KEY", None):
            raise ValueError(f"[ ! ] {self.__class__.__name__}: Could not retrieve field encryption key!")

        if settings.FIELD_ENCRYPTION_KEY == None:
            raise ValueError(f"[ ! ] {self.__class__.__name__}: Field encryption key is `None!`")

        self.__fernet = fernet.Fernet(settings.FIELD_ENCRYPTION_KEY.encode())
        
    def get_prep_value(self, value: Optional[str]):
        value = super().get_prep_value(value)
        if value:
            return self.__fernet.encrypt(value.encode()).decode()
        return value

    def from_db_value(self, value, expression, connection):
        if value is not None:
            return self.__fernet.decrypt(value.encode()).decode()
        return value


class IngressApiKey(models.Model):
    name = models.CharField(max_length=128)
    description = models.CharField(max_length=512)

    prefix = models.CharField(unique=True)
    key_hash = models.CharField(unique=True)

class LLMProvider(models.TextChoices): # Don't change that often, enum is ok
    OPENAI = "OPENAI", "OpenAI"
    GOOGLE = "GOOGLE", "Google"
    ANTHROPIC = "ANTHROPIC", "Anthropic"
    GROQ = "GROQ", "Groq"

class MessageSender(models.TextChoices):
    AGENT = "AGENT", "Agent",
    USER = "USER", "User"

class ProviderModels(models.Model):
    provider =  models.CharField(max_length=32, choices=LLMProvider.choices, default=LLMProvider.GOOGLE)
    model_slug = models.CharField(max_length=128)
    model_name = models.CharField()

class Agent(models.Model):
    name = models.CharField(max_length=256, default="My New Agent")
    description = models.CharField(max_length=1024)
    active = models.BooleanField(default=True)

    ingress_key = models.ForeignKey(IngressApiKey, on_delete=models.CASCADE, null=True) #TODO: change activity status
    egress_key = EncryptedCharField(null=False)

    provider_model = models.ForeignKey(ProviderModels, on_delete=models.CASCADE) 
    company = models.ForeignKey(Company, on_delete=models.CASCADE)

class Conversation(models.Model):
    title = models.CharField(max_length=32, null=True)
    agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, related_name="conversations")
    start_date = models.DateTimeField(default=timezone.now)

class Message(models.Model):
    conv_order = models.IntegerField()
    sender = models.CharField(max_length=32, choices=MessageSender.choices, default=MessageSender.AGENT)
    content = models.CharField(null=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
     


   