from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Avg, Count, Max, Min, Q
from django.db import transaction
from django.utils import timezone
from datetime import datetime, date
from decimal import Decimal
import json
import os

from .models import Student, Teacher, Parent, Course, Grade, GradeAlert, GradeImportLog
from .forms import (
    StudentForm, GradeForm, GradeSearchForm, GradeImportForm, 
    TeacherForm, ParentForm, AlertSearchForm, StatisticsForm
)


def is_admin(user):
    return user.is_superuser


def is_teacher(user):
    return hasattr(user, 'teacher')


def is_student_user(user):
    return hasattr(user, 'student')


def is_parent(user):
    return hasattr(user, 'parent')


def get_user_role(user):
    if is_admin(user):
        return 'admin'
    elif is_teacher(user):
        return 'teacher'
    elif is_student_user(user):
        return 'student'
    elif is_parent(user):
        return 'parent'
    return None


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('grades:home')
        else:
            messages.error(request, '用户名或密码错误')
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('grades:login')


@login_required
def home(request):
    role = get_user_role(request.user)
    context = {
        'role': role,
        'is_admin': is_admin(request.user),
        'is_teacher': is_teacher(request.user),
        'is_student': is_student_user(request.user),
        'is_parent': is_parent(request.user),
    }
    
    if is_admin(request.user) or is_teacher(request.user):
        alert_count = GradeAlert.objects.filter(is_read_teacher=False).count()
        context['alert_count'] = alert_count
        context['students_count'] = Student.objects.count()
        context['teachers_count'] = Teacher.objects.count()
        context['courses_count'] = Course.objects.count()
        context['recent_alerts'] = GradeAlert.objects.filter(is_read_teacher=False)[:5]
    
    if is_parent(request.user):
        parent = request.user.parent
        alert_count = GradeAlert.objects.filter(
            student=parent.student,
            is_read_parent=False
        ).count() if parent.student else 0
        context['alert_count'] = alert_count
    
    if is_student_user(request.user):
        student = request.user.student
        alert_count = GradeAlert.objects.filter(
            student=student,
            is_read_teacher=False
        ).count()
        context['alert_count'] = alert_count
    
    return render(request, 'home.html', context)


@login_required
def student_list(request):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    search_name = request.GET.get('name', '')
    search_class = request.GET.get('class_name', '')
    
    students = Student.objects.all()
    
    if search_name:
        students = students.filter(name__icontains=search_name)
    if search_class:
        students = students.filter(class_name__icontains=search_class)
    
    context = {
        'students': students,
        'search_name': search_name,
        'search_class': search_class,
    }
    return render(request, 'student_list.html', context)


@login_required
def student_add(request):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '学生信息添加成功')
            return redirect('grades:student_list')
    else:
        form = StudentForm()
    
    context = {
        'form': form,
        'edit_mode': False,
    }
    return render(request, 'student_form.html', context)


@login_required
def student_edit(request, pk):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, '学生信息修改成功')
            return redirect('grades:student_list')
    else:
        form = StudentForm(instance=student)
    
    context = {
        'form': form,
        'student': student,
        'edit_mode': True,
    }
    return render(request, 'student_form.html', context)


@login_required
def student_delete(request, pk):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, '学生信息删除成功')
        return redirect('grades:student_list')
    
    context = {
        'student': student,
    }
    return render(request, 'student_confirm_delete.html', context)


@login_required
def teacher_list(request):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    teachers = Teacher.objects.all()
    context = {
        'teachers': teachers,
    }
    return render(request, 'teacher_list.html', context)


@login_required
def parent_list(request):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    parents = Parent.objects.all()
    context = {
        'parents': parents,
    }
    return render(request, 'parent_list.html', context)


@login_required
def parent_add(request):
    if not is_admin(request.user):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    if request.method == 'POST':
        form = ParentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '家长信息添加成功')
            return redirect('grades:parent_list')
    else:
        form = ParentForm()
    
    context = {
        'form': form,
    }
    return render(request, 'parent_form.html', context)


@login_required
def grade_input(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    if request.method == 'POST':
        form = GradeForm(request.POST)
        if form.is_valid():
            grade = form.save(commit=False)
            if is_teacher(request.user):
                grade.entered_by = request.user.teacher
            
            existing_grade = Grade.objects.filter(
                student=grade.student,
                course=grade.course,
                score_type=grade.score_type,
                exam_date=grade.exam_date
            ).first()
            
            if existing_grade:
                messages.error(request, f'该学生{grade.course.name}的{grade.get_score_type_display()}成绩已存在')
            else:
                grade.save()
                check_and_create_alerts(grade)
                messages.success(request, '成绩录入成功')
                return redirect('grades:grade_input')
    else:
        form = GradeForm()
    
    context = {
        'form': form,
    }
    return render(request, 'grade_input.html', context)


def check_and_create_alerts(grade):
    if not grade.is_passing():
        GradeAlert.objects.create(
            student=grade.student,
            course=grade.course,
            grade=grade,
            alert_type='fail',
            alert_level='high' if grade.score < 50 else 'medium',
            message=f'{grade.student.name}的{grade.course.name}成绩为{grade.score}分，不及格',
            current_score=grade.score
        )
    
    previous_grades = Grade.objects.filter(
        student=grade.student,
        course=grade.course,
        score_type=grade.score_type
    ).exclude(pk=grade.pk).order_by('-exam_date')
    
    if previous_grades.exists():
        prev_grade = previous_grades.first()
        score_change = grade.score - prev_grade.score
        
        if score_change <= Decimal('-15'):
            GradeAlert.objects.create(
                student=grade.student,
                course=grade.course,
                grade=grade,
                alert_type='drop',
                alert_level='high',
                message=f'{grade.student.name}的{grade.course.name}成绩下降{abs(score_change)}分，需关注',
                current_score=grade.score,
                previous_score=prev_grade.score,
                score_change=score_change
            )
        elif score_change >= Decimal('15'):
            GradeAlert.objects.create(
                student=grade.student,
                course=grade.course,
                grade=grade,
                alert_type='improve',
                alert_level='low',
                message=f'{grade.student.name}的{grade.course.name}成绩进步{score_change}分',
                current_score=grade.score,
                previous_score=prev_grade.score,
                score_change=score_change
            )


@login_required
def grade_import(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    if request.method == 'POST':
        form = GradeImportForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES['excel_file']
            course = form.cleaned_data.get('course')
            score_type = form.cleaned_data.get('score_type', 'unit')
            
            try:
                import openpyxl
                wb = openpyxl.load_workbook(excel_file)
                ws = wb.active
                
                total_rows = 0
                success_rows = 0
                failed_rows = 0
                errors = []
                
                headers = [cell.value for cell in ws[1]]
                required_headers = ['学号', '姓名', '课程', '成绩']
                
                for req in required_headers:
                    if req not in headers:
                        messages.error(request, f'Excel文件缺少必填列：{req}')
                        return render(request, 'grade_import.html', {'form': form})
                
                student_id_idx = headers.index('学号')
                name_idx = headers.index('姓名')
                course_idx = headers.index('课程')
                score_idx = headers.index('成绩')
                
                exam_date_idx = headers.index('考试日期') if '考试日期' in headers else None
                score_type_idx = headers.index('成绩类型') if '成绩类型' in headers else None
                
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if not any(row):
                        continue
                    
                    total_rows += 1
                    
                    try:
                        student_id = str(row[student_id_idx]).strip() if row[student_id_idx] else ''
                        name = str(row[name_idx]).strip() if row[name_idx] else ''
                        course_name = str(row[course_idx]).strip() if row[course_idx] else ''
                        score_val = row[score_idx]
                        
                        if not student_id:
                            raise ValueError('学号为空')
                        if not name:
                            raise ValueError('姓名为空')
                        
                        try:
                            score = Decimal(str(score_val))
                        except (ValueError, TypeError):
                            raise ValueError(f'成绩格式错误：{score_val}')
                        
                        if score < 0 or score > 100:
                            raise ValueError(f'成绩超出范围：{score}')
                        
                        student = Student.objects.filter(student_id=student_id, name=name).first()
                        if not student:
                            student = Student.objects.filter(student_id=student_id).first()
                        if not student:
                            raise ValueError(f'学生不存在：{student_id} {name}')
                        
                        if course_name:
                            course_obj, created = Course.objects.get_or_create(name=course_name)
                        else:
                            course_obj = course
                        if not course_obj:
                            raise ValueError('未指定课程')
                        
                        if score_type_idx is not None and row[score_type_idx]:
                            row_score_type = str(row[score_type_idx]).strip()
                            type_map = {'单元测试': 'unit', '期中考试': 'midterm', '期末考试': 'final', 
                                       '月考': 'monthly', '小测': 'quiz', '其他': 'other'}
                            actual_score_type = type_map.get(row_score_type, score_type)
                        else:
                            actual_score_type = score_type
                        
                        exam_date = None
                        if exam_date_idx is not None and row[exam_date_idx]:
                            if isinstance(row[exam_date_idx], datetime):
                                exam_date = row[exam_date_idx].date()
                            else:
                                try:
                                    exam_date = datetime.strptime(str(row[exam_date_idx]), '%Y-%m-%d').date()
                                except:
                                    pass
                        
                        existing = Grade.objects.filter(
                            student=student,
                            course=course_obj,
                            score_type=actual_score_type,
                            exam_date=exam_date
                        ).first()
                        
                        if existing:
                            existing.score = score
                            if is_teacher(request.user):
                                existing.entered_by = request.user.teacher
                            existing.save()
                            check_and_create_alerts(existing)
                        else:
                            grade = Grade(
                                student=student,
                                course=course_obj,
                                score=score,
                                score_type=actual_score_type,
                                exam_date=exam_date
                            )
                            if is_teacher(request.user):
                                grade.entered_by = request.user.teacher
                            grade.save()
                            check_and_create_alerts(grade)
                        
                        success_rows += 1
                        
                    except Exception as e:
                        failed_rows += 1
                        errors.append(f'第{total_rows + 1}行: {str(e)}')
                
                import_log = GradeImportLog.objects.create(
                    file_name=excel_file.name,
                    uploaded_by=request.user,
                    total_rows=total_rows,
                    success_rows=success_rows,
                    failed_rows=failed_rows,
                    error_details='\n'.join(errors) if errors else None
                )
                
                if failed_rows > 0:
                    messages.warning(request, f'导入完成：成功{success_rows}条，失败{failed_rows}条。请查看导入日志。')
                else:
                    messages.success(request, f'导入完成：成功{success_rows}条')
                
                return redirect('grades:grade_list')
                
            except ImportError:
                messages.error(request, '请安装openpyxl库：pip install openpyxl')
            except Exception as e:
                messages.error(request, f'导入失败：{str(e)}')
    else:
        form = GradeImportForm()
    
    context = {
        'form': form,
    }
    return render(request, 'grade_import.html', context)


@login_required
def grade_list(request):
    if not (is_admin(request.user) or is_teacher(request.user) or is_student_user(request.user) or is_parent(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    form = GradeSearchForm(request.GET or None)
    grades = Grade.objects.all()
    
    if is_student_user(request.user):
        student = request.user.student
        grades = grades.filter(student=student)
    
    if is_parent(request.user):
        parent = request.user.parent
        if parent.student:
            grades = grades.filter(student=parent.student)
    
    if form.is_valid():
        student_name = form.cleaned_data.get('student_name')
        class_name = form.cleaned_data.get('class_name')
        course = form.cleaned_data.get('course')
        score_type = form.cleaned_data.get('score_type')
        
        if student_name:
            grades = grades.filter(student__name__icontains=student_name)
        if class_name:
            grades = grades.filter(student__class_name__icontains=class_name)
        if course:
            grades = grades.filter(course=course)
        if score_type:
            grades = grades.filter(score_type=score_type)
    
    context = {
        'grades': grades,
        'form': form,
    }
    return render(request, 'grade_list.html', context)


@login_required
def grade_edit(request, pk):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    grade = get_object_or_404(Grade, pk=pk)
    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade)
        if form.is_valid():
            grade = form.save()
            check_and_create_alerts(grade)
            messages.success(request, '成绩修改成功')
            return redirect('grades:grade_list')
    else:
        form = GradeForm(instance=grade)
    
    context = {
        'form': form,
        'grade': grade,
    }
    return render(request, 'grade_form.html', context)


@login_required
def alert_list(request):
    if not (is_admin(request.user) or is_teacher(request.user) or is_parent(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    form = AlertSearchForm(request.GET or None)
    alerts = GradeAlert.objects.all()
    
    if is_teacher(request.user):
        pass
    elif is_parent(request.user):
        parent = request.user.parent
        if parent.student:
            alerts = alerts.filter(student=parent.student)
    
    if form.is_valid():
        alert_type = form.cleaned_data.get('alert_type')
        alert_level = form.cleaned_data.get('alert_level')
        is_read = form.cleaned_data.get('is_read')
        
        if alert_type:
            alerts = alerts.filter(alert_type=alert_type)
        if alert_level:
            alerts = alerts.filter(alert_level=alert_level)
        if is_read == '0':
            if is_teacher(request.user) or is_admin(request.user):
                alerts = alerts.filter(is_read_teacher=False)
            elif is_parent(request.user):
                alerts = alerts.filter(is_read_parent=False)
        elif is_read == '1':
            if is_teacher(request.user) or is_admin(request.user):
                alerts = alerts.filter(is_read_teacher=True)
            elif is_parent(request.user):
                alerts = alerts.filter(is_read_parent=True)
    
    context = {
        'alerts': alerts,
        'form': form,
    }
    return render(request, 'alert_list.html', context)


@login_required
def alert_read(request, pk):
    if not (is_admin(request.user) or is_teacher(request.user) or is_parent(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    alert = get_object_or_404(GradeAlert, pk=pk)
    
    if is_teacher(request.user) or is_admin(request.user):
        alert.is_read_teacher = True
    elif is_parent(request.user):
        alert.is_read_parent = True
    
    alert.save()
    return redirect('grades:alert_list')


@login_required
def statistics(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    form = StatisticsForm(request.GET or None)
    context = {'form': form}
    
    grades = Grade.objects.all()
    
    if form.is_valid():
        class_name = form.cleaned_data.get('class_name')
        course = form.cleaned_data.get('course')
        score_type = form.cleaned_data.get('score_type')
        
        if class_name:
            grades = grades.filter(student__class_name__icontains=class_name)
        if course:
            grades = grades.filter(course=course)
        if score_type:
            grades = grades.filter(score_type=score_type)
    
    if grades.exists():
        stats = grades.aggregate(
            avg_score=Avg('score'),
            max_score=Max('score'),
            min_score=Min('score'),
            total_count=Count('id')
        )
        context.update(stats)
        
        pass_count = grades.filter(score__gte=60).count()
        fail_count = grades.filter(score__lt=60).count()
        context['pass_count'] = pass_count
        context['fail_count'] = fail_count
        context['pass_rate'] = round(pass_count / stats['total_count'] * 100, 2) if stats['total_count'] > 0 else 0
        
        class_stats = grades.values('student__class_name').annotate(
            avg_score=Avg('score'),
            student_count=Count('student', distinct=True),
            grade_count=Count('id')
        ).order_by('-avg_score')
        context['class_stats'] = class_stats
        
        course_stats = grades.values('course__name').annotate(
            avg_score=Avg('score'),
            max_score=Max('score'),
            min_score=Min('score'),
            grade_count=Count('id')
        ).order_by('-avg_score')
        context['course_stats'] = course_stats
        
        class_names = json.dumps([s['student__class_name'] for s in class_stats])
        class_avgs = json.dumps([float(s['avg_score']) for s in class_stats])
        course_names = json.dumps([s['course__name'] for s in course_stats])
        course_avgs = json.dumps([float(s['avg_score']) for s in course_stats])
        
        context['class_names'] = class_names
        context['class_avgs'] = class_avgs
        context['course_names'] = course_names
        context['course_avgs'] = course_avgs
        context['pass_count_json'] = json.dumps([pass_count, fail_count])
    
    return render(request, 'statistics.html', context)


@login_required
def student_rankings(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    form = StatisticsForm(request.GET or None)
    context = {'form': form}
    
    students = Student.objects.all()
    
    if form.is_valid():
        class_name = form.cleaned_data.get('class_name')
        if class_name:
            students = students.filter(class_name__icontains=class_name)
    
    student_scores = []
    for student in students:
        grades = Grade.objects.filter(student=student)
        if form.is_valid():
            course = form.cleaned_data.get('course')
            score_type = form.cleaned_data.get('score_type')
            if course:
                grades = grades.filter(course=course)
            if score_type:
                grades = grades.filter(score_type=score_type)
        
        if grades.exists():
            avg_score = grades.aggregate(avg=Avg('score'))['avg']
            grade_count = grades.count()
            student_scores.append({
                'student': student,
                'avg_score': avg_score,
                'grade_count': grade_count,
            })
    
    student_scores.sort(key=lambda x: x['avg_score'], reverse=True)
    
    for idx, item in enumerate(student_scores, 1):
        item['rank'] = idx
    
    context['student_scores'] = student_scores
    
    if student_scores:
        rankings_names = json.dumps([item['student'].name for item in student_scores[:10]])
        rankings_scores = json.dumps([float(item['avg_score']) for item in student_scores[:10]])
        context['rankings_names'] = rankings_names
        context['rankings_scores'] = rankings_scores
    
    return render(request, 'student_rankings.html', context)


@login_required
def export_grade_report(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    report_type = request.GET.get('type', 'class')
    class_name = request.GET.get('class_name', '')
    course = request.GET.get('course', '')
    student_id = request.GET.get('student_id', '')
    
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
        
        wb = openpyxl.Workbook()
        ws = wb.active
        
        header_font = Font(bold=True, size=14)
        cell_font = Font(size=11)
        center_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font_white = Font(bold=True, size=11, color='FFFFFF')
        
        if report_type == 'student' and student_id:
            student = get_object_or_404(Student, student_id=student_id)
            ws.title = '个人成绩报表'
            
            ws['A1'] = '个人成绩报表'
            ws['A1'].font = header_font
            ws.merge_cells('A1:F1')
            ws['A1'].alignment = center_alignment
            
            ws['A3'] = '学号：'
            ws['B3'] = student.student_id
            ws['C3'] = '姓名：'
            ws['D3'] = student.name
            ws['A4'] = '班级：'
            ws['B4'] = student.class_name
            ws['C4'] = '性别：'
            ws['D4'] = student.gender
            
            ws['A6'] = '序号'
            ws['B6'] = '课程'
            ws['C6'] = '成绩类型'
            ws['D6'] = '考试日期'
            ws['E6'] = '成绩'
            ws['F6'] = '等级'
            
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                ws[f'{col}6'].font = header_font_white
                ws[f'{col}6'].fill = header_fill
                ws[f'{col}6'].alignment = center_alignment
                ws[f'{col}6'].border = thin_border
            
            grades = Grade.objects.filter(student=student).order_by('course__name', '-exam_date')
            
            for idx, grade in enumerate(grades, 1):
                row = idx + 6
                ws[f'A{row}'] = idx
                ws[f'B{row}'] = grade.course.name
                ws[f'C{row}'] = grade.get_score_type_display()
                ws[f'D{row}'] = grade.exam_date.strftime('%Y-%m-%d') if grade.exam_date else ''
                ws[f'E{row}'] = float(grade.score)
                ws[f'F{row}'] = grade.get_grade_level()
                
                for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                    ws[f'{col}{row}'].alignment = center_alignment
                    ws[f'{col}{row}'].border = thin_border
            
            avg_score = grades.aggregate(avg=Avg('score'))['avg']
            pass_count = grades.filter(score__gte=60).count()
            total_count = grades.count()
            
            row = len(grades) + 8
            ws[f'A{row}'] = '统计信息'
            ws[f'A{row}'].font = Font(bold=True)
            ws.merge_cells(f'A{row}:F{row}')
            
            row += 1
            ws[f'A{row}'] = '平均分：'
            ws[f'B{row}'] = f'{float(avg_score):.2f}' if avg_score else '0.00'
            ws[f'C{row}'] = '及格率：'
            ws[f'D{row}'] = f'{pass_count/total_count*100:.1f}%' if total_count > 0 else '0%'
            ws[f'E{row}'] = '总科目数：'
            ws[f'F{row}'] = total_count
            
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                ws.column_dimensions[col].width = 15
        
        else:
            ws.title = '班级成绩报表'
            
            ws['A1'] = '班级成绩报表'
            ws['A1'].font = header_font
            ws.merge_cells('A1:H1')
            ws['A1'].alignment = center_alignment
            
            headers = ['学号', '姓名', '班级', '课程', '成绩类型', '考试日期', '成绩', '等级']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=3, column=col, value=header)
                cell.font = header_font_white
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = thin_border
            
            grades = Grade.objects.all().order_by('student__class_name', 'student__name', 'course__name')
            
            if class_name:
                grades = grades.filter(student__class_name__icontains=class_name)
            if course:
                grades = grades.filter(course__name__icontains=course)
            
            for idx, grade in enumerate(grades, 1):
                row = idx + 3
                data = [
                    grade.student.student_id,
                    grade.student.name,
                    grade.student.class_name,
                    grade.course.name,
                    grade.get_score_type_display(),
                    grade.exam_date.strftime('%Y-%m-%d') if grade.exam_date else '',
                    float(grade.score),
                    grade.get_grade_level()
                ]
                for col, value in enumerate(data, 1):
                    cell = ws.cell(row=row, column=col, value=value)
                    cell.alignment = center_alignment
                    cell.border = thin_border
            
            col_widths = [15, 12, 15, 15, 12, 12, 10, 10]
            for idx, width in enumerate(col_widths, 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = width
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename=grade_report_{datetime.now().strftime("%Y%m%d%H%M%S")}.xlsx'
        wb.save(response)
        return response
        
    except ImportError:
        messages.error(request, '请安装openpyxl库：pip install openpyxl')
        return redirect('grades:statistics')
    except Exception as e:
        messages.error(request, f'导出失败：{str(e)}')
        return redirect('grades:statistics')


@login_required
def my_grades(request):
    if not (is_student_user(request.user) or is_parent(request.user)):
        messages.error(request, '您没有权限访问此页面')
        return redirect('grades:home')
    
    if is_student_user(request.user):
        student = request.user.student
    else:
        parent = request.user.parent
        student = parent.student
        if not student:
            messages.error(request, '尚未关联学生信息')
            return redirect('grades:home')
    
    grades = Grade.objects.filter(student=student).order_by('-exam_date', '-created_at')
    
    stats = {}
    if grades.exists():
        avg_score = grades.aggregate(avg=Avg('score'))['avg']
        pass_count = grades.filter(score__gte=60).count()
        total_count = grades.count()
        
        stats = {
            'avg_score': avg_score,
            'pass_count': pass_count,
            'fail_count': total_count - pass_count,
            'total_count': total_count,
            'pass_rate': round(pass_count / total_count * 100, 2) if total_count > 0 else 0,
        }
        
        course_stats = grades.values('course__name').annotate(
            avg_score=Avg('score'),
            grade_count=Count('id')
        )
        stats['course_stats'] = course_stats
    
    context = {
        'student': student,
        'grades': grades,
        'stats': stats,
    }
    return render(request, 'my_grades.html', context)
