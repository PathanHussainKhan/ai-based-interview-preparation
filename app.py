from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from config import Config
from models import db, User, InterviewSession, InterviewQuestion
from ai_engine import generate_questions_for_session, evaluate_answer, generate_session_summary
from functools import wraps
import os
import json

app = Flask(__name__)
app.config.from_object(Config)

# Helper function to check MySQL connectivity pre-flight and select correct URI
def get_working_db_uri():
    if Config.USE_MYSQL:
        try:
            from sqlalchemy import create_engine
            engine = create_engine(Config.MYSQL_URI, connect_args={'connect_timeout': 2})
            with engine.connect() as conn:
                pass
            engine.dispose()
            return Config.MYSQL_URI
        except Exception as e:
            print(f"Note: Primary MySQL DB connection failed ({e}). Falling back to SQLite ('interview_prep.db')...")
            return Config.SQLITE_URI
    return Config.SQLITE_URI

app.config['SQLALCHEMY_DATABASE_URI'] = get_working_db_uri()

# Initialize SQLAlchemy with verified working DB URI
db.init_app(app)

# Create tables if not exist
with app.app_context():
    db.create_all()
    print(f"Database initialized successfully using: {app.config['SQLALCHEMY_DATABASE_URI']}")


# Helper decorator for login required routes
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Context processor to make current user available in templates
@app.context_processor
def inject_user():
    current_user = None
    if 'user_id' in session:
        current_user = db.session.get(User, session['user_id'])
    return dict(current_user=current_user)


# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        target_role = request.form.get('target_role', 'Python Developer')
        experience_level = request.form.get('experience_level', 'Mid Level')

        if not username or not email or not password:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html')

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or Email already registered. Please login.', 'warning')
            return redirect(url_for('login'))

        new_user = User(
            username=username,
            email=email,
            target_role=target_role,
            experience_level=experience_level
        )
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        session['user_id'] = new_user.id
        session['username'] = new_user.username
        flash(f'Account created successfully! Welcome, {new_user.username}.', 'success')
        return redirect(url_for('setup'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email_or_user = request.form.get('email_or_user', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter(
            (User.email == email_or_user) | (User.username == email_or_user)
        ).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Welcome back, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username/email or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/setup')
@login_required
def setup():
    return render_template('setup.html')


@app.route('/api/setup_interview', methods=['POST'])
@login_required
def api_setup_interview():
    data = request.json or {}
    job_role = data.get('job_role', 'Python Developer')
    interview_type = data.get('interview_type', 'Technical')
    experience_level = data.get('experience_level', 'Mid Level')
    total_questions = int(data.get('total_questions', 5))

    user_id = session['user_id']

    # Create new Interview Session
    new_session = InterviewSession(
        user_id=user_id,
        job_role=job_role,
        interview_type=interview_type,
        experience_level=experience_level,
        total_questions=total_questions,
        status='in_progress'
    )
    db.session.add(new_session)
    db.session.commit()

    # Generate Questions
    questions_data = generate_questions_for_session(
        job_role=job_role,
        interview_type=interview_type,
        experience_level=experience_level,
        total_questions=total_questions
    )

    for q_data in questions_data:
        q_item = InterviewQuestion(
            session_id=new_session.id,
            question_number=q_data['question_number'],
            question_text=q_data['question_text'],
            category=q_data['category'],
            difficulty=q_data['difficulty'],
            model_answer=q_data['model_answer'],
            missing_key_points=", ".join(q_data['keywords'])
        )
        db.session.add(q_item)

    db.session.commit()

    return jsonify({
        'status': 'success',
        'session_id': new_session.id,
        'redirect_url': url_for('interview_room', session_id=new_session.id)
    })


@app.route('/interview/<int:session_id>')
@login_required
def interview_room(session_id):
    interview_sess = InterviewSession.query.get_or_404(session_id)
    if interview_sess.user_id != session['user_id']:
        flash('Unauthorized access to interview session.', 'danger')
        return redirect(url_for('dashboard'))

    return render_template('interview.html', interview_session=interview_sess)


@app.route('/api/session/<int:session_id>', methods=['GET'])
@login_required
def api_get_session(session_id):
    interview_sess = InterviewSession.query.get_or_404(session_id)
    if interview_sess.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    questions = InterviewQuestion.query.filter_by(session_id=session_id).order_by(InterviewQuestion.question_number).all()

    return jsonify({
        'session': interview_sess.to_dict(),
        'questions': [q.to_dict() for q in questions]
    })


@app.route('/api/submit_answer', methods=['POST'])
@login_required
def api_submit_answer():
    data = request.json or {}
    question_id = data.get('question_id')
    candidate_answer = data.get('candidate_answer', '').strip()
    time_taken = int(data.get('time_taken_seconds', 0))

    question = InterviewQuestion.query.get_or_404(question_id)
    interview_sess = db.session.get(InterviewSession, question.session_id)

    if interview_sess.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    # Extract keywords list
    keywords_list = [k.strip() for k in (question.missing_key_points or "").split(',') if k.strip()]

    # Run AI evaluation
    eval_result = evaluate_answer(
        question_text=question.question_text,
        candidate_answer=candidate_answer,
        keywords=keywords_list,
        model_answer=question.model_answer,
        job_role=interview_sess.job_role
    )

    # Save question evaluation
    question.candidate_answer = candidate_answer
    question.technical_score = eval_result['technical_score']
    question.communication_score = eval_result['communication_score']
    question.problem_solving_score = eval_result['problem_solving_score']
    question.overall_score = eval_result['overall_score']
    question.ai_feedback = eval_result['ai_feedback']
    question.missing_key_points = eval_result['missing_key_points']
    question.time_taken_seconds = time_taken

    db.session.commit()

    # Update completed question count
    completed_count = InterviewQuestion.query.filter(
        InterviewQuestion.session_id == interview_sess.id,
        InterviewQuestion.candidate_answer != None,
        InterviewQuestion.candidate_answer != ''
    ).count()

    interview_sess.completed_questions = completed_count
    db.session.commit()

    return jsonify({
        'status': 'success',
        'evaluation': eval_result,
        'question': question.to_dict(),
        'completed_questions': completed_count
    })


@app.route('/api/finish_interview', methods=['POST'])
@login_required
def api_finish_interview():
    data = request.json or {}
    session_id = data.get('session_id')

    interview_sess = InterviewSession.query.get_or_404(session_id)
    if interview_sess.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    questions = InterviewQuestion.query.filter_by(session_id=session_id).all()
    q_data = [q.to_dict() for q in questions]

    summary = generate_session_summary(q_data)

    interview_sess.overall_score = summary['overall_score']
    interview_sess.technical_score = summary['technical_score']
    interview_sess.communication_score = summary['communication_score']
    interview_sess.problem_solving_score = summary['problem_solving_score']
    interview_sess.summary_feedback = summary['summary_feedback']
    interview_sess.strengths = summary['strengths']
    interview_sess.areas_for_improvement = summary['areas_for_improvement']
    interview_sess.status = 'completed'

    db.session.commit()

    return jsonify({
        'status': 'success',
        'report_url': url_for('report', session_id=interview_sess.id)
    })


@app.route('/report/<int:session_id>')
@login_required
def report(session_id):
    interview_sess = InterviewSession.query.get_or_404(session_id)
    if interview_sess.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))

    questions = InterviewQuestion.query.filter_by(session_id=session_id).order_by(InterviewQuestion.question_number).all()
    return render_template('report.html', interview_session=interview_sess, questions=questions)


@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    user_sessions = InterviewSession.query.filter_by(user_id=user_id).order_by(InterviewSession.created_at.desc()).all()

    # Calculate statistics
    total_interviews = len(user_sessions)
    completed_sessions = [s for s in user_sessions if s.status == 'completed']
    avg_score = round(sum(s.overall_score for s in completed_sessions) / max(len(completed_sessions), 1), 1) if completed_sessions else 0

    return render_template(
        'dashboard.html',
        sessions=user_sessions,
        total_interviews=total_interviews,
        completed_interviews=len(completed_sessions),
        avg_score=avg_score
    )


@app.route('/api/user/analytics')
@login_required
def api_user_analytics():
    user_id = session['user_id']
    sessions = InterviewSession.query.filter_by(user_id=user_id, status='completed').order_by(InterviewSession.created_at.asc()).all()

    scores_over_time = []
    labels = []
    tech_scores = []
    comm_scores = []
    ps_scores = []

    for s in sessions:
        labels.append(s.created_at.strftime('%b %d'))
        scores_over_time.append(s.overall_score)
        tech_scores.append(s.technical_score)
        comm_scores.append(s.communication_score)
        ps_scores.append(s.problem_solving_score)

    return jsonify({
        'labels': labels,
        'scores_over_time': scores_over_time,
        'tech_scores': tech_scores,
        'comm_scores': comm_scores,
        'ps_scores': ps_scores,
        'avg_tech': round(sum(tech_scores) / max(len(tech_scores), 1), 1) if tech_scores else 0,
        'avg_comm': round(sum(comm_scores) / max(len(comm_scores), 1), 1) if comm_scores else 0,
        'avg_ps': round(sum(ps_scores) / max(len(ps_scores), 1), 1) if ps_scores else 0
    })


# --- NEW EXTENDED REST API ENDPOINTS ---

@app.route('/api/health', methods=['GET'])
def api_health():
    """
    Health check endpoint providing status of DB, Gemini AI engine, and application metadata.
    """
    gemini_key = os.environ.get('GEMINI_API_KEY') or getattr(Config, 'GEMINI_API_KEY', '')
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    is_sqlite = 'sqlite' in db_uri.lower()
    
    db_status = "healthy (SQLite)" if is_sqlite else "healthy (MySQL)"
    try:
        db.session.execute(db.select(1)).first()
    except Exception as e:
        db_status = f"unhealthy ({e})"
        
    return jsonify({
        'status': 'online',
        'database': db_status,
        'database_uri_type': 'sqlite' if is_sqlite else 'mysql',
        'gemini_api_configured': bool(gemini_key),
        'version': '1.1.0'
    })


@app.route('/api/questions/bank', methods=['GET'])
def api_questions_bank():
    """
    Returns available question roles, categories, and difficulties from preset banks.
    """
    from ai_engine import QUESTION_BANKS
    roles_info = {}
    for role, categories in QUESTION_BANKS.items():
        roles_info[role] = {
            'categories': list(categories.keys()),
            'sample_count': sum(len(qs) for qs in categories.values())
        }
    return jsonify({
        'status': 'success',
        'roles': list(QUESTION_BANKS.keys()),
        'details': roles_info
    })


@app.route('/api/generate_question', methods=['POST'])
def api_generate_question():
    """
    Standalone API endpoint to generate interview questions on demand.
    """
    data = request.json or {}
    job_role = data.get('job_role', 'Python Developer')
    interview_type = data.get('interview_type', 'Technical')
    experience_level = data.get('experience_level', 'Mid Level')
    count = int(data.get('count', 1))

    questions = generate_questions_for_session(job_role, interview_type, experience_level, total_questions=count)
    return jsonify({
        'status': 'success',
        'job_role': job_role,
        'interview_type': interview_type,
        'experience_level': experience_level,
        'questions': questions
    })


@app.route('/api/evaluate_answer', methods=['POST'])
def api_evaluate_standalone_answer():
    """
    Standalone API endpoint to evaluate a candidate's answer without requiring a session.
    """
    data = request.json or {}
    question_text = data.get('question_text', '').strip()
    candidate_answer = data.get('candidate_answer', '').strip()
    keywords = data.get('keywords', [])
    model_answer = data.get('model_answer', '')
    job_role = data.get('job_role', 'Python Developer')

    if not question_text:
        return jsonify({'error': 'question_text is required'}), 400

    eval_result = evaluate_answer(
        question_text=question_text,
        candidate_answer=candidate_answer,
        keywords=keywords,
        model_answer=model_answer,
        job_role=job_role
    )
    return jsonify({
        'status': 'success',
        'evaluation': eval_result
    })


@app.route('/api/quick_prep', methods=['POST'])
def api_quick_prep():
    """
    Instant Q&A prep challenge endpoint returning a single question.
    """
    data = request.json or {}
    job_role = data.get('job_role', 'Python Developer')
    interview_type = data.get('interview_type', 'Technical')
    experience_level = data.get('experience_level', 'Mid Level')

    questions = generate_questions_for_session(job_role, interview_type, experience_level, total_questions=1)
    if questions:
        return jsonify({
            'status': 'success',
            'question': questions[0]
        })
    return jsonify({'error': 'Could not generate prep question'}), 500


@app.route('/api/session/<int:session_id>/export', methods=['GET'])
@login_required
def api_export_session(session_id):
    """
    Exports a completed interview session with all questions, candidate answers, scores, and feedback.
    """
    interview_sess = InterviewSession.query.get_or_404(session_id)
    if interview_sess.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403

    questions = InterviewQuestion.query.filter_by(session_id=session_id).order_by(InterviewQuestion.question_number).all()

    return jsonify({
        'status': 'success',
        'session_summary': interview_sess.to_dict(),
        'questions_and_evaluations': [q.to_dict() for q in questions]
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

