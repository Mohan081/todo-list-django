
from pathlib import Path
from django.conf import settings
from django.http import HttpResponse


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import Task


# User Registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
        else:
            print(form.errors)

    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


# Home Page
@login_required
def home(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()

        if title:
            Task.objects.create(
                title=title,
                user=request.user
            )

        return redirect('home')

    tasks = Task.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'todo/index.html', {'tasks': tasks})


# Complete / Undo Task
@login_required
@require_POST
def complete_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        user=request.user
    )

    task.completed = not task.completed
    task.save()

    return redirect('home')


# Delete Task
@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        user=request.user
    )

    task.delete()

    return redirect('home')


def service_worker(request):
    file_path = (
        settings.BASE_DIR
        / "todo"
        / "static"
        / "todo"
        / "service-worker.js"
    )

    content = file_path.read_text(encoding="utf-8")

    return HttpResponse(
        content,
        content_type="application/javascript"
    )