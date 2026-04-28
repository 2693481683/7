from django import forms
from .models import Student, Grade, Course


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'class_name', 'gender']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'class_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['student', 'course', 'score']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-control'}),
            'course': forms.Select(attrs={'class': 'form-control'}),
            'score': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100', 'step': '0.01'}),
        }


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
