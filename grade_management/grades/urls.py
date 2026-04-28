from django.urls import path
from . import views

app_name = 'grades'

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('', views.home, name='home'),
    
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_add, name='student_add'),
    path('students/<int:pk>/edit/', views.student_edit, name='student_edit'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    
    path('grades/input/', views.grade_input, name='grade_input'),
    path('grades/list/', views.grade_list, name='grade_list'),
    
    path('teachers/', views.teacher_list, name='teacher_list'),
]
