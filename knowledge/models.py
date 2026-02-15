from django.db import models

class KnowledgeBase(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    keywords = models.CharField(max_length=255, help_text="Comma separated keywords")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question
