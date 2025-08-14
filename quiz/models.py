# quiz/models.py
from django.db import models
from django.utils import timezone

class QuizSet(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    quiz_set = models.ForeignKey(QuizSet, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=500)

    def __str__(self):
        return self.text

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.question.text[:50]} - {self.text}"

class Participant(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Result(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE)
    quiz_set = models.ForeignKey(QuizSet, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_marks = models.IntegerField()
    time_taken = models.DurationField() # Stores the time spent
    submitted_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.participant.name} - {self.quiz_set.title}"