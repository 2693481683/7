from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import Student, Grade, Course, Teacher, Parent


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'class_name', 'gender', 'phone', 'user']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'class_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['student', 'course', 'score', 'score_type', 'exam_date']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-control'}),
            'course': forms.Select(attrs={'class': 'form-control'}),
            'score': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100', 'step': '0.01'}),
            'score_type': forms.Select(attrs={'class': 'form-control'}),
            'exam_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
    
    def clean_score(self):
        score = self.cleaned_data.get('score')
        if score is not None:
            if score < 0 or score > 100:
                raise forms.ValidationError('成绩必须在0-100分之间')
        return score


class GradeSearchForm(forms.Form):
    student_name = forms.CharField(
        required=False,
        label='学生姓名',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入学生姓名'})
    )
    class_name = forms.CharField(
        required=False,
        label='班级',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入班级'})
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        required=False,
        label='课程',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    score_type = forms.ChoiceField(
        choices=[('', '全部')] + list(Grade.GRADE_TYPES),
        required=False,
        label='成绩类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class GradeImportForm(forms.Form):
    excel_file = forms.FileField(
        label='选择Excel文件',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.xlsx,.xls'})
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        required=False,
        label='默认课程（如Excel中未指定）',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    score_type = forms.ChoiceField(
        choices=Grade.GRADE_TYPES,
        required=False,
        label='默认成绩类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def clean_excel_file(self):
        file = self.cleaned_data.get('excel_file')
        if file:
            ext = file.name.split('.')[-1].lower()
            if ext not in ['xlsx', 'xls']:
                raise forms.ValidationError('请上传Excel文件（.xlsx或.xls格式）')
        return file


class GradeBatchForm(forms.Form):
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        label='课程',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    score_type = forms.ChoiceField(
        choices=Grade.GRADE_TYPES,
        label='成绩类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    exam_date = forms.DateField(
        required=False,
        label='考试日期',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['teacher_id', 'name', 'phone', 'user']
        widgets = {
            'teacher_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
        }


class ParentForm(forms.ModelForm):
    class Meta:
        model = Parent
        fields = ['parent_id', 'name', 'student', 'phone', 'relationship', 'user']
        widgets = {
            'parent_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'student': forms.Select(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'relationship': forms.Select(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
        }


class AlertSearchForm(forms.Form):
    alert_type = forms.ChoiceField(
        choices=[('', '全部')] + list(GradeAlert.ALERT_TYPES),
        required=False,
        label='预警类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    alert_level = forms.ChoiceField(
        choices=[('', '全部')] + list(GradeAlert.ALERT_LEVELS),
        required=False,
        label='预警级别',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    is_read = forms.ChoiceField(
        choices=[('', '全部'), ('0', '未读'), ('1', '已读')],
        required=False,
        label='阅读状态',
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class StatisticsForm(forms.Form):
    class_name = forms.CharField(
        required=False,
        label='班级',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入班级（留空则全部）'})
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        required=False,
        label='课程',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    score_type = forms.ChoiceField(
        choices=[('', '全部')] + list(Grade.GRADE_TYPES),
        required=False,
        label='成绩类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )


from .models import GradeAlert
