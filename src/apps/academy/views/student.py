from django.shortcuts import render

from src.utils import webapp_access, Role

student_only = webapp_access(roles=[Role.STUDENT])


@student_only
def student_home(request):
    return render(request, "student/home.html")