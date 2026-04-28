from django.contrib import admin
from .models import Student, Teacher, Course, Grade


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'name', 'class_name', 'gender', 'created_at']
    search_fields = ['student_id', 'name', 'class_name']
    list_filter = ['class_name', 'gender', 'created_at']
    ordering = ['-created_at']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['teacher_id', 'name', 'user', 'created_at']
    search_fields = ['teacher_id', 'name']
    list_filter = ['created_at']
    ordering = ['-created_at']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']
    ordering = ['-created_at']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'score', 'entered_by', 'created_at']
    search_fields = ['student__name', 'student__class_name', 'course__name']
    list_filter = ['course', 'created_at']
    ordering = ['-created_at']
