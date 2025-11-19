from django.db import models
from django.contrib.auth.models import User


class Exam(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exams')
    created_at = models.DateTimeField(auto_now_add=True)


def __str__(self):
    return self.title


class Question(models.Model):
    MULTIPLE_CHOICE = 'mcq'
    TYPE_CHOICES = [(MULTIPLE_CHOICE, 'Multiple Choice')]


    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    qtype = models.CharField(max_length=10, choices=TYPE_CHOICES, default=MULTIPLE_CHOICE)
    # store choices as JSON or as related model; for simplicity, use JSON
    choices = models.JSONField(default=list) # e.g. [{"id": "a", "text": "Option 1"}, ...]
    correct_choice = models.CharField(max_length=100)
    marks = models.IntegerField(default=1)
    
def __str__(self):

    return f"Q: {self.text[:40]}"


class Submission(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='submissions')
    submitted_at = models.DateTimeField(auto_now_add=True)
    total_marks = models.FloatField(default=0)


class Answer(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.CharField(max_length=100, blank=True, null=True)
    obtained_marks = models.FloatField(default=0)