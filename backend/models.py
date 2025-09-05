from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # 'admin', 'teacher', or 'student'
    last_login = db.Column(db.DateTime)

    def is_authenticated(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    @property
    def is_active(self):
        return True


class Student(db.Model):
    __tablename__ = 'student'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100))
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    date_of_birth = db.Column(db.Date)
    admission_date = db.Column(db.DateTime, default=datetime.utcnow)
    current_courses = db.Column(db.String(100))
    contact_number = db.Column(db.String(20))
    address = db.Column(db.Text)
    current_gpa = db.Column(db.Float, default=0.0)
    
    # Relationship with User table
    user = db.relationship('User', backref=db.backref('student', uselist=False))


class Teacher(db.Model):
    __tablename__ = 'teacher'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100))
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    qualification = db.Column(db.String(200))
    joining_date = db.Column(db.DateTime, default=datetime.utcnow)
    contact_number = db.Column(db.String(20))
    address = db.Column(db.Text)

    # Relationships
    user = db.relationship('User', backref=db.backref('teacher', uselist=False))
    courses = db.relationship('Courses', backref=db.backref('teachers', lazy=True))


class Courses(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    credits = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f'<Course {self.course_id} - {self.name}>'


class Marks(db.Model):
    __tablename__ = 'marks'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    exam_name = db.Column(db.String(100), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)
    exam_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    student = db.relationship('Student', backref=db.backref('marks', lazy=True))
    course = db.relationship('Courses', backref=db.backref('marks', lazy=True))


