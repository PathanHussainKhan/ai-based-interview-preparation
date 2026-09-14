import sys
import unittest
from app import app, db
from models import User, InterviewSession, InterviewQuestion
from ai_engine import generate_questions_for_session, evaluate_answer, generate_session_summary

class TestAIInterviewApp(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_homepage(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'PrepAI', response.data)

    def test_user_registration_and_login(self):
        # Register test
        res_reg = self.client.post('/register', data={
            'username': 'testcandidate',
            'email': 'test@example.com',
            'password': 'Password123!',
            'target_role': 'Python Developer',
            'experience_level': 'Mid Level'
        }, follow_redirects=True)
        self.assertEqual(res_reg.status_code, 200)

        # Login test
        res_login = self.client.post('/login', data={
            'email_or_user': 'testcandidate',
            'password': 'Password123!'
        }, follow_redirects=True)
        self.assertEqual(res_login.status_code, 200)

    def test_ai_question_generation(self):
        questions = generate_questions_for_session('Python Developer', 'Technical', 'Mid Level', total_questions=3)
        self.assertEqual(len(questions), 3)
        self.assertIn('question_text', questions[0])
        self.assertIn('model_answer', questions[0])

    def test_ai_answer_evaluation(self):
        q_text = "Explain the difference between deep copy and shallow copy in Python."
        answer = "A shallow copy creates a new compound object and inserts references to original items, while deep copy recursively copies nested objects."
        keywords = ["shallow", "deep", "copy", "nested", "reference"]
        model_ans = "Shallow copy references inner objects while deep copy duplicates them."

        result = evaluate_answer(q_text, answer, keywords, model_ans, job_role="Python Developer")
        self.assertGreater(result['technical_score'], 50)
        self.assertGreater(result['overall_score'], 50)
        self.assertIsNotNone(result['ai_feedback'])

    def test_api_health(self):
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'online')
        self.assertIn('database', data)

    def test_api_questions_bank(self):
        res = self.client.get('/api/questions/bank')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertIn('Python Developer', data['roles'])

    def test_api_generate_question(self):
        res = self.client.post('/api/generate_question', json={
            'job_role': 'Python Developer',
            'interview_type': 'Technical',
            'experience_level': 'Senior Level',
            'count': 2
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(len(data['questions']), 2)

    def test_api_evaluate_answer(self):
        res = self.client.post('/api/evaluate_answer', json={
            'question_text': 'What is GIL in Python?',
            'candidate_answer': 'Global Interpreter Lock limits CPython thread execution to one thread at a time for CPU-bound tasks.',
            'keywords': ['GIL', 'thread', 'lock', 'CPython'],
            'model_answer': 'The GIL prevents multi-threaded Python execution of bytecode.',
            'job_role': 'Python Developer'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertIn('evaluation', data)
        self.assertGreater(data['evaluation']['overall_score'], 40)

    def test_api_quick_prep(self):
        res = self.client.post('/api/quick_prep', json={'job_role': 'Web Developer'})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertIn('question_text', data['question'])

if __name__ == '__main__':
    unittest.main()

