from django.db import models

# Create your models here.


class Company(models.Model):
    id: int 

    name = models.CharField(max_length=128)
    industry = models.CharField(max_length=64) 

    def __str__(self):
        return f"{self.id}|{self.name}|{self.industry}"


    

class Member(models.Model):
    id: int

    name = models.CharField(max_length=128)
    position = models.CharField(max_length=64)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    c_email = models.EmailField()

    def __str__(self) -> str:
        return f"{self.name}|{self.id}"

