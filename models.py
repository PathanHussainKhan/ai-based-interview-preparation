from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    target_role = db.Column(db.String(80), default='Python Developer')
    experience_level = db.Column(db.String(50), default='Mid Level')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    sessions = db.relationship('InterviewSession', backref='user', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'target_role': self.target_role,
            'experience_level': self.experience_level,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }


class InterviewSession(db.Model):
    __tablename__ = 'interview_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    job_role = db.Column(db.String(100), nullable=False) # e.g. Python Developer, Web Developer, AI/ML Engineer
    interview_type = db.Column(db.String(50), nullable=False) # e.g. Technical, HR, Behavioral, System Design
    experience_level = db.Column(db.String(50), nullable=False) # e.g. Entry Level, Mid Level, Senior
    total_questions = db.Column(db.Integer, default=5)
    completed_questions = db.Column(db.Integer, default=0)
    overall_score = db.Column(db.Float, default=0.0) # 0-100
    technical_score = db.Column(db.Float, default=0.0)
    communication_score = db.Column(db.Float, default=0.0)
    problem_solving_score = db.Column(db.Float, default=0.0)
    summary_feedback = db.Column(db.Text, nullable=True)
    strengths = db.Column(db.Text, nullable=True) # JSON or newline separated text
    areas_for_improvement = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='in_progress') # 'in_progress', 'completed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    questions = db.relationship('InterviewQuestion', backref='session', lazy=True, cascade="all, delete-orphan", order_by="InterviewQuestion.question_number")

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'job_role': self.job_role,
            'interview_type': self.interview_type,
            'experience_level': self.experience_level,
            'total_questions': self.total_questions,
            'completed_questions': self.completed_questions,
            'overall_score': round(self.overall_score, 1),
            'technical_score': round(self.technical_score, 1),
            'communication_score': round(self.communication_score, 1),
            'problem_solving_score': round(self.problem_solving_score, 1),
            'summary_feedback': self.summary_feedback,
            'strengths': self.strengths,
            'areas_for_improvement': self.areas_for_improvement,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M')
        }


class InterviewQuestion(db.Model):
    __tablename__ = 'interview_questions'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('interview_sessions.id'), nullable=False)
    question_number = db.Column(db.Integer, nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(80), nullable=False) # e.g. Core Syntax, Memory Management, Algorithms, Soft Skills
    difficulty = db.Column(db.String(20), default='Medium')
    candidate_answer = db.Column(db.Text, nullable=True)
    technical_score = db.Column(db.Float, default=0.0) # 0-100
    communication_score = db.Column(db.Float, default=0.0)
    problem_solving_score = db.Column(db.Float, default=0.0)
    overall_score = db.Column(db.Float, default=0.0)
    ai_feedback = db.Column(db.Text, nullable=True)
    model_answer = db.Column(db.Text, nullable=True)
    missing_key_points = db.Column(db.Text, nullable=True)
    time_taken_seconds = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'question_number': self.question_number,
            'question_text': self.question_text,
            'category': self.category,
            'difficulty': self.difficulty,
            'candidate_answer': self.candidate_answer or "",
            'technical_score': round(self.technical_score, 1),
            'communication_score': round(self.communication_score, 1),
            'problem_solving_score': round(self.problem_solving_score, 1),
            'overall_score': round(self.overall_score, 1),
            'ai_feedback': self.ai_feedback or "",
            'model_answer': self.model_answer or "",
            'missing_key_points': self.missing_key_points or "",
            'time_taken_seconds': self.time_taken_seconds
        }
