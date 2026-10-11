from django.db import models

# Create your models here.

class IngressApiKey(models.Model):
    id: int
    name = models.CharField(max_length=128)
    description = models.CharField(max_length=512)

    prefix = models.CharField(unique=True)
    key_hash = models.CharField(unique=True)


class Agent(models.Model):
    id : int
    name = models.CharField(max_length=256, default="My New Agent")
    active = models.BooleanField(default=True)
    key = models.ForeignKey(IngressApiKey, on_delete=models.CASCADE) #TODO: change activity status



   