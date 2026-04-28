from django.db import models
from django.contrib.auth.models import User


class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True, verbose_name='学号')
    name = models.CharField(max_length=50, verbose_name='姓名')
    class_name = models.CharField(max_length=50, verbose_name='班级')
    gender = models.CharField(max_length=10, choices=[('男', '男'), ('女', '女')], verbose_name='性别')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '学生'
        verbose_name_plural = '学生'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student_id} - {self.name}'


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    teacher_id = models.CharField(max_length=20, unique=True, verbose_name='工号')
    name = models.CharField(max_length=50, verbose_name='姓名')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '教师'
        verbose_name_plural = '教师'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.teacher_id} - {self.name}'


class Course(models.Model):
    name = models.CharField(max_length=100, verbose_name='课程名称')
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='授课教师')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '课程'
        verbose_name_plural = '课程'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name='学生')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    score = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='成绩')
    entered_by = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='录入教师')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='录入时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '成绩'
        verbose_name_plural = '成绩'
        unique_together = ['student', 'course']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student.name} - {self.course.name}: {self.score}'
