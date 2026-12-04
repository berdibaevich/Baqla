from django.urls import path
from ..views import student_home

urlpatterns = [
    path("", student_home, name="student_home"),
    # path("tasks/", student_tasks, name="student_tasks"),
]