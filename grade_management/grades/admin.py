from django.contrib import admin
from .models import Student, Teacher, Parent, Course, Grade, GradeAlert, GradeImportLog


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'name', 'class_name', 'gender', 'phone', 'user', 'created_at']
    search_fields = ['student_id', 'name', 'class_name']
    list_filter = ['class_name', 'gender', 'created_at']
    ordering = ['-created_at']
    raw_id_fields = ['user']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['teacher_id', 'name', 'phone', 'user', 'created_at']
    search_fields = ['teacher_id', 'name']
    list_filter = ['created_at']
    ordering = ['-created_at']
    raw_id_fields = ['user']


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ['parent_id', 'name', 'relationship', 'student', 'phone', 'user', 'created_at']
    search_fields = ['parent_id', 'name', 'student__name']
    list_filter = ['relationship', 'created_at']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'student']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']
    ordering = ['-created_at']
    raw_id_fields = ['teacher']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'score', 'score_type', 'exam_date', 'entered_by', 'is_passing', 'get_grade_level', 'created_at']
    search_fields = ['student__name', 'student__class_name', 'course__name']
    list_filter = ['course', 'score_type', 'exam_date', 'created_at']
    ordering = ['-created_at']
    raw_id_fields = ['student', 'course', 'entered_by']
    
    def is_passing(self, obj):
        return obj.is_passing()
    is_passing.boolean = True
    is_passing.short_description = '是否及格'


@admin.register(GradeAlert)
class GradeAlertAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'alert_type', 'alert_level', 'current_score', 'is_read_teacher', 'is_read_parent', 'created_at']
    search_fields = ['student__name', 'course__name', 'message']
    list_filter = ['alert_type', 'alert_level', 'is_read_teacher', 'is_read_parent', 'created_at']
    ordering = ['-created_at']
    raw_id_fields = ['student', 'course', 'grade']


@admin.register(GradeImportLog)
class GradeImportLogAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'uploaded_by', 'total_rows', 'success_rows', 'failed_rows', 'created_at']
    search_fields = ['file_name', 'uploaded_by__username']
    list_filter = ['created_at']
    ordering = ['-created_at']
    raw_id_fields = ['uploaded_by']
