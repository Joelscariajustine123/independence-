# quiz/admin.py
from django.contrib import admin
from .models import QuizSet, Question, Choice, Participant, Result

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4 # Provide 4 choice fields by default

class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]

admin.site.register(QuizSet)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Choice)
admin.site.register(Participant)
admin.site.register(Result)