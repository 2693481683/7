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
    
    path('teachers/', views.teacher_list, name='teacher_list'),
    
    path('parents/', views.parent_list, name='parent_list'),
    path('parents/add/', views.parent_add, name='parent_add'),
    
    path('grades/input/', views.grade_input, name='grade_input'),
    path('grades/list/', views.grade_list, name='grade_list'),
    path('grades/<int:pk>/edit/', views.grade_edit, name='grade_edit'),
    path('grades/import/', views.grade_import, name='grade_import'),
    
    path('alerts/', views.alert_list, name='alert_list'),
    path('alerts/<int:pk>/read/', views.alert_read, name='alert_read'),
    
    path('statistics/', views.statistics, name='statistics'),
    path('rankings/', views.student_rankings, name='student_rankings'),
    
    path('export/', views.export_grade_report, name='export_grade_report'),
    
    path('my-grades/', views.my_grades, name='my_grades'),
]
