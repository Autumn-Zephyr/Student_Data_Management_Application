from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from datetime import datetime
from functools import wraps

from .models import db, User, Student, Teacher, Courses

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.user_type != 'admin':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard/')
@login_required
@admin_required
def dashboard(): 
    stats = {
        'total_students': len(Student.query.all()), 
        'total_teachers': len(Teacher.query.all()), 
        'total_classes': len(Courses.query.all())
    }
    return render_template('admin/dashboard.html', stats=stats)

@admin_bp.route('/manage-students/', methods=['GET', 'POST'])
@admin_required
def manage_students():
    if request.method == 'POST':
        try:
            # Create User first
            user = User(
                email=request.form['email'],
                password=generate_password_hash(request.form['password'], method='pbkdf2:sha256'),
                user_type='student'
            )
            db.session.add(user)
            db.session.flush()  # Get user.id without committing

            # Create Student with user_id
            student = Student(
                user_id=user.id,
                first_name=request.form['first_name'],
                last_name=request.form['last_name'],
                roll_number=request.form['roll_number'],
                date_of_birth=datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d'),
                class_section=request.form['class_section'],
                contact_number=request.form['contact_number'],
                address=request.form['address']
            )
            db.session.add(student)
            db.session.commit()
            flash('Student added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding student: {str(e)}', 'danger')
        return redirect(url_for('admin.manage_students'))

    students = Student.query.all()
    return render_template('admin/manage_students.html', students=students)

@admin_bp.route('/manage-courses/', methods=['GET', 'POST'])
@admin_required
def manage_courses():
    if request.method == 'POST':
        try:
            course_id = request.form['course_id']
            name = request.form['name']
            credit = request.form['credits']
            course = Courses(course_id=course_id, name=name, credits=int(credit))
            db.session.add(course)
            db.session.commit()
            flash('Course added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding course: {str(e)}', 'danger')
        return redirect(url_for('admin.manage_courses'))
    courses = Courses.query.all()
    return render_template('admin/manage_courses.html', courses=courses)

@admin_bp.route('/manage-teachers/', methods=['GET', 'POST'])
@admin_required
def manage_teachers():
    courses = Courses.query.all()
    if request.method == 'POST':
        try:
            # Create User first
            user = User(
                email=request.form['email'],
                password=generate_password_hash(request.form['password'], method='pbkdf2:sha256'),
                user_type='teacher'
            )
            db.session.add(user)
            db.session.flush()  # Get user.id without committing

            # Create Teacher with user_id
            teacher = Teacher(
                user_id=user.id,
                first_name=request.form['first_name'],
                last_name=request.form['last_name'],
                employee_id=request.form['employee_id'],
                course_id=int(request.form['course_id']),
                qualification=request.form['qualification'],
                contact_number=request.form['contact_number'],
                address=request.form['address']
            )
            db.session.add(teacher)
            db.session.commit()
            flash('Teacher added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding teacher: {str(e)}', 'danger')
        return redirect(url_for('admin.manage_teachers'))

    teachers = Teacher.query.all()
    return render_template('admin/manage_teachers.html', teachers=teachers, courses=courses)

@admin_bp.route('/analytics/')
@admin_required
def analytics():
    return render_template('admin/analytics.html')
