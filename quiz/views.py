# quiz/views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import QuizSet, Question, Participant, Result
from .forms import ParticipantForm
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta
import json

def home(request):
    """View for the home/registration page."""
    if request.method == 'POST':
        form = ParticipantForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # Get or create participant
            participant, created = Participant.objects.get_or_create(
                email=email,
                defaults={'name': form.cleaned_data['name']}
            )
            request.session['participant_id'] = participant.id
            return redirect('quiz_selection')
    else:
        form = ParticipantForm()
    return render(request, 'quiz/home.html', {'form': form})

def quiz_selection(request):
    """View to select a quiz set."""
    participant_id = request.session.get('participant_id')
    if not participant_id:
        return redirect('home')
    
    quiz_sets = QuizSet.objects.all()
    participant = Participant.objects.get(id=participant_id)
    # Exclude sets the participant has already taken
    taken_quiz_sets = Result.objects.filter(participant=participant).values_list('quiz_set_id', flat=True)
    available_sets = quiz_sets.exclude(id__in=taken_quiz_sets)
    
    return render(request, 'quiz/quiz_selection.html', {'quiz_sets': available_sets})

def quiz_view(request, set_id):
    """View to display the quiz questions and timer."""
    participant_id = request.session.get('participant_id')
    if not participant_id:
        return redirect('home')

    quiz_set = get_object_or_404(QuizSet, id=set_id)
    # Store quiz start time in session
    request.session['quiz_start_time'] = datetime.now().isoformat()
    
    return render(request, 'quiz/quiz_view.html', {'quiz_set': quiz_set})


@require_POST
def submit_quiz(request, set_id):
    """View to handle quiz submission and calculate results."""
    participant_id = request.session.get('participant_id')
    if not participant_id:
        return JsonResponse({'error': 'Authentication failed'}, status=403)

    quiz_set = get_object_or_404(QuizSet, id=set_id)
    participant = get_object_or_404(Participant, id=participant_id)
    data = json.loads(request.body)
    answers = data.get('answers', {})
    
    score = 0
    total_marks = quiz_set.questions.count()
    
    for question in quiz_set.questions.all():
        correct_choice = question.choices.get(is_correct=True)
        user_choice_id = answers.get(str(question.id))
        if user_choice_id and int(user_choice_id) == correct_choice.id:
            score += 1
            
    # Calculate time taken
    start_time_str = request.session.get('quiz_start_time')
    start_time = datetime.fromisoformat(start_time_str)
    time_taken = datetime.now() - start_time
    
    # Save the result
    result = Result.objects.create(
        participant=participant,
        quiz_set=quiz_set,
        score=score,
        total_marks=total_marks,
        time_taken=time_taken
    )
    
    # Clear session data for the quiz
    del request.session['quiz_start_time']
    
    # Store result_id in session to show on the result page
    request.session['result_id'] = result.id
    
    return JsonResponse({'redirect_url': '/result/'})


def result_view(request):
    """View to display the individual result."""
    result_id = request.session.get('result_id')
    if not result_id:
        return redirect('home')

    result = get_object_or_404(Result, id=result_id)
    # Format time_taken for display
    total_seconds = int(result.time_taken.total_seconds())
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    time_taken_formatted = f"{minutes} min {seconds} sec"
    
    return render(request, 'quiz/result.html', {'result': result, 'time_taken_formatted': time_taken_formatted})

def scoreboard(request):
    """View to display the public scoreboard."""
    results = Result.objects.select_related('participant', 'quiz_set').order_by('-score', 'time_taken')
    
    formatted_results = []
    for result in results:
        total_seconds = int(result.time_taken.total_seconds())
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        formatted_results.append({
            'name': result.participant.name,
            'email': result.participant.email,
            'score': result.score,
            'total_marks': result.total_marks,
            'quiz_set': result.quiz_set.title,
            'time_taken': f"{minutes} min {seconds} sec"
        })
        
    return render(request, 'quiz/scoreboard.html', {'results': formatted_results})