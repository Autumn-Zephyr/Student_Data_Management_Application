from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from werkzeug.security import check_password_hash, generate_password_hash

from .models import db, Teacher, Student, Courses

teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.user_type != 'teacher':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@teacher_bp.route('/dashboard/')
@login_required
@teacher_required
def dashboard():
    return render_template('teachers/dashboard.html')

@teacher_bp.route('/manage-students/', methods=['GET', 'POST'])
@teacher_required
def manage_students():
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    students = []
    if teacher and hasattr(teacher, 'course_id'):
        students = Student.query.filter_by(class_section=teacher.course_id).all()
    # Optionally handle POST for adding/updating students if needed
    return render_template('teachers/manage_students.html', students=students)

@teacher_bp.route('/analytics/', methods=['GET'])
@teacher_required
def analytics():
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    stats = {}
    students = []
    if teacher and hasattr(teacher, 'course_id'):
        students = Student.query.filter_by(class_section=teacher.course_id).all()
        stats['total_students'] = len(students)
        # Add more analytics as needed
    return render_template('teachers/analytics.html', stats=stats, students=students)

@teacher_bp.route('/view-stats/')
@teacher_required
def view_stats():
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    stats = {}
    if teacher and hasattr(teacher, 'course_id'):
        stats['total_students'] = Student.query.filter_by(class_section=teacher.course_id).count()
    return render_template('teachers/view_stats.html', stats=stats)

@teacher_bp.route('/my-course-details/')
@teacher_required
def my_course_details():
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    course = Courses.query.get(teacher.course_id) if teacher and hasattr(teacher, 'course_id') else None
    return render_template('teachers/my_course_details.html', teacher=teacher, course=course)

@teacher_bp.route('/profile/', methods=['GET', 'POST'])
@teacher_required
def profile():
    teacher = Teacher.query.filter_by(user_id=current_user.id).first()
    teacher_details = {
        'first_name': teacher.first_name,
        'last_name': teacher.last_name,
        'employee_id': teacher.employee_id,
        'qualification': teacher.qualification,
        'joining_date': teacher.joining_date.strftime('%Y-%m-%d') if teacher.joining_date else '',
        'contact_number': teacher.contact_number,
        'address': teacher.address,
        'course': teacher.courses.name if hasattr(teacher, 'courses') and teacher.courses else 'N/A',
        'email': teacher.user.email if teacher.user else 'N/A'
    }

    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        user = teacher.user

        if not check_password_hash(user.password, old_password):
            flash('Old password is incorrect.', 'danger')
        elif new_password != confirm_password:
            flash('New password and confirmation do not match.', 'danger')
        elif len(new_password) < 6:
            flash('New password must be at least 6 characters.', 'danger')
        else:
            user.password = generate_password_hash(new_password, method='pbkdf2:sha256')
            db.session.commit()
            flash('Password updated successfully!', 'success')
        return redirect(url_for('teacher.profile'))

    return render_template('teachers/profile.html', teacher=teacher_details)
