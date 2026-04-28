from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Student, Teacher, Course, Grade
from .forms import StudentForm, GradeForm, GradeSearchForm


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, '用户名或密码错误')
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    is_admin = request.user.is_superuser
    is_teacher = hasattr(request.user, 'teacher')
    
    context = {
        'is_admin': is_admin,
        'is_teacher': is_teacher,
    }
    return render(request, 'home.html', context)


@login_required
def student_list(request):
    if not request.user.is_superuser:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    students = Student.objects.all()
    context = {
        'students': students,
    }
    return render(request, 'student_list.html', context)


@login_required
def student_add(request):
    if not request.user.is_superuser:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '学生信息添加成功')
            return redirect('student_list')
    else:
        form = StudentForm()
    
    context = {
        'form': form,
    }
    return render(request, 'student_form.html', context)


@login_required
def student_edit(request, pk):
    if not request.user.is_superuser:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, '学生信息修改成功')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    
    context = {
        'form': form,
        'student': student,
    }
    return render(request, 'student_form.html', context)


@login_required
def student_delete(request, pk):
    if not request.user.is_superuser:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, '学生信息删除成功')
        return redirect('student_list')
    
    context = {
        'student': student,
    }
    return render(request, 'student_confirm_delete.html', context)


@login_required
def grade_input(request):
    if not (request.user.is_superuser or hasattr(request.user, 'teacher')):
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    if request.method == 'POST':
        form = GradeForm(request.POST)
        if form.is_valid():
            grade = form.save(commit=False)
            if hasattr(request.user, 'teacher'):
                grade.entered_by = request.user.teacher
            grade.save()
            messages.success(request, '成绩录入成功')
            return redirect('grade_input')
    else:
        form = GradeForm()
    
    context = {
        'form': form,
    }
    return render(request, 'grade_input.html', context)


@login_required
def grade_list(request):
    if not (request.user.is_superuser or hasattr(request.user, 'teacher')):
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    form = GradeSearchForm(request.GET or None)
    grades = Grade.objects.all()
    
    if form.is_valid():
        student_name = form.cleaned_data.get('student_name')
        class_name = form.cleaned_data.get('class_name')
        
        if student_name:
            grades = grades.filter(student__name__icontains=student_name)
        if class_name:
            grades = grades.filter(student__class_name__icontains=class_name)
    
    context = {
        'grades': grades,
        'form': form,
    }
    return render(request, 'grade_list.html', context)


@login_required
def teacher_list(request):
    if not request.user.is_superuser:
        messages.error(request, '您没有权限访问此页面')
        return redirect('home')
    
    teachers = Teacher.objects.all()
    context = {
        'teachers': teachers,
    }
    return render(request, 'teacher_list.html', context)
