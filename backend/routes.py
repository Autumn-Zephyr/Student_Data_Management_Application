from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from .models import User, db, Student, Teacher, Courses

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_type = request.form.get('user_type')
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(email=email, user_type=user_type).first()

        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.')
            return redirect(url_for('auth.login'))

        login_user(user, remember=remember)
        session['user_id'] = user.id
        session.permanent = True
        if user.user_type == 'admin':
            return redirect(url_for('admin.dashboard'))
        if user.user_type == 'teacher':
            teacher = Teacher.query.filter_by(user_id=user.id).first()
            if teacher:
                session['teacher_id'] = teacher.id
                return redirect(url_for('teacher.dashboard'))
            else:
                flash('Teacher profile not found.')
                return redirect(url_for('auth.login'))  
        if user.user_type == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student:
                session['student_id'] = student.id
                return redirect(url_for('student.dashboard'))
            else:
                flash('Student profile not found.')
                return redirect(url_for('auth.login'))

    return render_template('login.html')

@auth_bp.route('/logout/')
@login_required
def logout():
    session.pop('user_id', None)
    logout_user()
    return redirect(url_for('auth.login'))

