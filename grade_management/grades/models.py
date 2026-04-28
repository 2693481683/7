from django.db import models
from django.contrib.auth.models import User
from django.db.models import Avg, Count
from decimal import Decimal


class Student(models.Model):
    user = models.OneToOneField(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='用户账户'
    )
    student_id = models.CharField(max_length=20, unique=True, verbose_name='学号', db_index=True)
    name = models.CharField(max_length=50, verbose_name='姓名', db_index=True)
    class_name = models.CharField(max_length=50, verbose_name='班级', db_index=True)
    gender = models.CharField(max_length=10, choices=[('男', '男'), ('女', '女')], verbose_name='性别')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '学生'
        verbose_name_plural = '学生'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student_id']),
            models.Index(fields=['name']),
            models.Index(fields=['class_name']),
        ]

    def __str__(self):
        return f'{self.student_id} - {self.name}'
    
    def get_average_score(self):
        grades = self.grade_set.all()
        if grades:
            return grades.aggregate(avg=Avg('score'))['avg']
        return Decimal('0')
    
    def get_grade_count(self):
        return self.grade_set.count()
    
    def has_parent(self):
        return hasattr(self, 'parent')


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    teacher_id = models.CharField(max_length=20, unique=True, verbose_name='工号', db_index=True)
    name = models.CharField(max_length=50, verbose_name='姓名')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '教师'
        verbose_name_plural = '教师'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['teacher_id']),
        ]

    def __str__(self):
        return f'{self.teacher_id} - {self.name}'


class Parent(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    parent_id = models.CharField(max_length=20, unique=True, verbose_name='家长编号', db_index=True)
    name = models.CharField(max_length=50, verbose_name='姓名')
    student = models.ForeignKey(
        Student, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='关联学生',
        related_name='parent'
    )
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')
    relationship = models.CharField(
        max_length=20, 
        choices=[('父亲', '父亲'), ('母亲', '母亲'), ('监护人', '监护人')],
        verbose_name='关系',
        default='监护人'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '家长'
        verbose_name_plural = '家长'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['parent_id']),
        ]

    def __str__(self):
        return f'{self.parent_id} - {self.name} ({self.relationship})'


class Course(models.Model):
    name = models.CharField(max_length=100, verbose_name='课程名称', db_index=True)
    teacher = models.ForeignKey(
        Teacher, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='授课教师'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '课程'
        verbose_name_plural = '课程'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return self.name
    
    def get_average_score(self):
        grades = self.grade_set.all()
        if grades:
            return grades.aggregate(avg=Avg('score'))['avg']
        return Decimal('0')


class Grade(models.Model):
    GRADE_TYPES = [
        ('unit', '单元测试'),
        ('midterm', '期中考试'),
        ('final', '期末考试'),
        ('monthly', '月考'),
        ('quiz', '小测'),
        ('other', '其他'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name='学生')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    score = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='成绩')
    score_type = models.CharField(
        max_length=20, 
        choices=GRADE_TYPES, 
        default='unit', 
        verbose_name='成绩类型',
        db_index=True
    )
    exam_date = models.DateField(null=True, blank=True, verbose_name='考试日期')
    entered_by = models.ForeignKey(
        Teacher, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='录入教师'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='录入时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '成绩'
        verbose_name_plural = '成绩'
        ordering = ['-created_at']
        unique_together = ['student', 'course', 'score_type', 'exam_date']
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['course']),
            models.Index(fields=['score_type']),
            models.Index(fields=['exam_date']),
            models.Index(fields=['student', 'course']),
        ]

    def __str__(self):
        return f'{self.student.name} - {self.course.name}: {self.score}'
    
    def is_passing(self):
        return self.score >= Decimal('60')
    
    def get_grade_level(self):
        if self.score >= Decimal('90'):
            return '优秀'
        elif self.score >= Decimal('80'):
            return '良好'
        elif self.score >= Decimal('70'):
            return '中等'
        elif self.score >= Decimal('60'):
            return '及格'
        else:
            return '不及格'


class GradeAlert(models.Model):
    ALERT_TYPES = [
        ('fail', '不及格预警'),
        ('drop', '成绩下降预警'),
        ('improve', '进步提醒'),
    ]
    
    ALERT_LEVELS = [
        ('low', '低'),
        ('medium', '中'),
        ('high', '高'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name='学生')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    grade = models.ForeignKey(
        Grade, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='关联成绩'
    )
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES, verbose_name='预警类型')
    alert_level = models.CharField(max_length=10, choices=ALERT_LEVELS, default='medium', verbose_name='预警级别')
    message = models.TextField(verbose_name='预警信息')
    current_score = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='当前成绩')
    previous_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='上次成绩')
    score_change = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='成绩变化')
    is_read_teacher = models.BooleanField(default=False, verbose_name='教师已读')
    is_read_parent = models.BooleanField(default=False, verbose_name='家长已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '成绩预警'
        verbose_name_plural = '成绩预警'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['alert_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.student.name} - {self.get_alert_type_display()}: {self.message[:50]}'


class GradeImportLog(models.Model):
    file_name = models.CharField(max_length=200, verbose_name='文件名')
    uploaded_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        verbose_name='上传人'
    )
    total_rows = models.IntegerField(default=0, verbose_name='总行数')
    success_rows = models.IntegerField(default=0, verbose_name='成功行数')
    failed_rows = models.IntegerField(default=0, verbose_name='失败行数')
    error_details = models.TextField(blank=True, null=True, verbose_name='错误详情')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='导入时间')

    class Meta:
        verbose_name = '成绩导入日志'
        verbose_name_plural = '成绩导入日志'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.file_name} - {self.created_at}'
