# quiz/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('select/', views.quiz_selection, name='quiz_selection'),
    path('quiz/<int:set_id>/', views.quiz_view, name='quiz_view'),
    path('submit/<int:set_id>/', views.submit_quiz, name='submit_quiz'),
    path('result/', views.result_view, name='result_view'),
    path('scoreboard/', views.scoreboard, name='scoreboard'),
]