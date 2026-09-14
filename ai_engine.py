import random
import json
import re
import os
import requests
from config import Config


# Preset question bank for high-quality fallback & offline dynamic generation
QUESTION_BANKS = {
    "Python Developer": {
        "Technical": [
            {
                "question": "Explain the difference between deep copy and shallow copy in Python. When would you use each?",
                "category": "Core Syntax & Memory",
                "difficulty": "Medium",
                "keywords": ["copy", "shallow", "deep", "deepcopy", "reference", "mutable", "nested", "objects"],
                "model_answer": "A shallow copy creates a new compound object and inserts references into it to the objects found in the original. A deep copy creates a new object and recursively inserts copies of the objects found in the original. Use shallow copy for flat objects or when referencing child objects is intended; use deep copy when modifying nested mutable structures without affecting the source."
            },
            {
                "question": "How do Python Decorators work under the hood? Write a brief conceptual example of a decorator that measures function execution time.",
                "category": "Advanced Python",
                "difficulty": "Hard",
                "keywords": ["wrapper", "function", "higher-order", "functools", "wraps", "arguments", "*args", "**kwargs", "time"],
                "model_answer": "Decorators are functions that take another function as an argument, extend its behavior without modifying it, and return a new function. Under the hood, Python syntactic sugar @decorator calls decorator(func). A time-measuring decorator records start_time = time.time(), calls func(*args, **kwargs), records end_time, and prints the duration."
            },
            {
                "question": "What are Python Generators and how do they differ from regular functions returning lists? Explain the yield keyword.",
                "category": "Memory & Performance",
                "difficulty": "Medium",
                "keywords": ["yield", "iterator", "generator", "memory", "lazy evaluation", "next()", "stream"],
                "model_answer": "Generators are special functions that use the 'yield' keyword to return an iterator. Unlike regular functions that calculate all values at once and return a list in memory, generators yield items one at a time on demand (lazy evaluation), making them extremely memory efficient for processing large datasets."
            },
            {
                "question": "How does Python handle memory management and Garbage Collection (GC)? What is the role of Reference Counting and the gc module?",
                "category": "Architecture & Internals",
                "difficulty": "Hard",
                "keywords": ["reference counting", "garbage collection", "cyclical", "gc", "dealloc", "ref count", "generations"],
                "model_answer": "Python primarily uses reference counting for memory management. Every object keeps track of how many references point to it; when count drops to zero, memory is freed immediately. To handle reference cycles (where objects reference each other), Python incorporates a cyclic garbage collector organized in three generations."
            },
            {
                "question": "What is the Global Interpreter Lock (GIL) in CPython, and how does it impact multi-threading vs multi-processing?",
                "category": "Concurrency",
                "difficulty": "Hard",
                "keywords": ["GIL", "CPython", "mutex", "thread", "multiprocessing", "CPU-bound", "I/O-bound", "concurrency"],
                "model_answer": "The GIL is a mutex that protects access to Python objects, preventing multiple threads from executing Python bytecodes at once. This means multi-threading cannot achieve true CPU parallelism for CPU-bound tasks in CPython. For CPU-bound work, multiprocessing should be used; multi-threading remains beneficial for I/O-bound operations."
            }
        ],
        "HR": [
            {
                "question": "Tell me about a challenging Python bug you encountered in a project. How did you diagnose and resolve it?",
                "category": "Problem Solving & Behavioral",
                "difficulty": "Medium",
                "keywords": ["debugging", "logger", "pdb", "root cause", "testing", "resolution", "prevention"],
                "model_answer": "A strong answer uses the STAR method (Situation, Task, Action, Result). Describe isolating the issue using logging/debuggers (like pdb), writing unit tests to reproduce the edge case, applying the fix, and adding regression tests."
            },
            {
                "question": "How do you ensure your Python code remains maintainable, readable, and adheres to PEP 8 standards in a team environment?",
                "category": "Code Quality & Teamwork",
                "difficulty": "Easy",
                "keywords": ["PEP8", "black", "flake8", "linting", "type hinting", "docstrings", "code review", "CI/CD"],
                "model_answer": "By using automated linters and formatters like Black, Flake8, and ruff, incorporating type hints, enforcing code review practices, writing docstrings, and integrating lint checks into pre-commit hooks or CI/CD pipelines."
            }
        ]
    },
    "Web Developer": {
        "Technical": [
            {
                "question": "Explain the Event Loop in JavaScript. How do microtasks (Promises) and macrotasks (setTimeout) execute in order?",
                "category": "JavaScript Core",
                "difficulty": "Hard",
                "keywords": ["call stack", "event loop", "callback queue", "microtask", "macrotask", "promise", "settimeout", "async"],
                "model_answer": "The Event Loop monitors the call stack and callback queues. Synchronous code executes first on the Call Stack. When the stack is clear, the Event Loop processes ALL pending microtasks (Promise reactions, process.nextTick) before picking the next single macrotask (setTimeout, setInterval, I/O)."
            },
            {
                "question": "Compare SSR (Server-Side Rendering) vs CSR (Client-Side Rendering) vs SSG (Static Site Generation). What are the trade-offs for SEO and initial load time?",
                "category": "Frontend Architecture",
                "difficulty": "Medium",
                "keywords": ["SSR", "CSR", "SSG", "SEO", "hydration", "TTFB", "FCP", "performance"],
                "model_answer": "CSR renders HTML via JS in the browser (fast navigation, but slower initial load and weaker default SEO). SSR renders HTML per request on the server (great SEO and fast initial FCP, higher server load). SSG pre-builds HTML at compile time (fastest CDN response, excellent for static content)."
            },
            {
                "question": "What is CORS (Cross-Origin Resource Sharing), why is it enforced by browsers, and how do you configure preflight requests on the backend?",
                "category": "Web Security & APIs",
                "difficulty": "Medium",
                "keywords": ["CORS", "origin", "headers", "OPTIONS", "preflight", "Access-Control-Allow-Origin", "security"],
                "model_answer": "CORS is a browser security mechanism restricting web pages from making requests to a different domain than the one that served the page. For non-simple requests, browsers send an HTTP OPTIONS preflight request to check Access-Control-Allow-Origin, Allow-Methods, and Allow-Headers."
            },
            {
                "question": "How does the browser CSS Rendering Pipeline work (DOM -> CSSOM -> Render Tree -> Layout -> Paint -> Composite)? How do you optimize for 60fps?",
                "category": "Web Performance",
                "difficulty": "Hard",
                "keywords": ["DOM", "CSSOM", "render tree", "layout", "paint", "reflow", "repaint", "transform", "opacity", "hardware acceleration"],
                "model_answer": "The browser parses HTML to DOM and CSS to CSSOM, combines them into the Render Tree, calculates positions (Layout/Reflow), paints pixels (Paint), and composites layers. To achieve 60fps, avoid layout triggers during animation by using transform and opacity, which use GPU compositing."
            }
        ],
        "HR": [
            {
                "question": "How do you handle cross-browser compatibility issues and legacy browser support in modern web apps?",
                "category": "Engineering Practices",
                "difficulty": "Medium",
                "keywords": ["testing", "babel", "autoprefixer", "polyfills", "feature detection", "graceful degradation"],
                "model_answer": "By establishing baseline browser support matrices, utilizing automated tools like Autoprefixer and Babel, leveraging feature detection (CSS @supports or Modernizr) over user-agent sniffing, and performing cross-browser testing."
            }
        ]
    },
    "AI/ML Engineer": {
        "Technical": [
            {
                "question": "Explain the Overfitting vs Underfitting trade-off in Machine Learning. What techniques do you use to detect and mitigate overfitting?",
                "category": "ML Theory",
                "difficulty": "Medium",
                "keywords": ["bias", "variance", "regularization", "dropout", "cross-validation", "early stopping", "dataset size", "L1/L2"],
                "model_answer": "Overfitting happens when a model learns noise and details in training data (high variance, low bias), failing to generalize. Underfitting occurs when the model is too simple (high bias). To mitigate overfitting: use L1/L2 regularization, dropout, data augmentation, cross-validation, and early stopping."
            },
            {
                "question": "What is the Transformer architecture, and how does the Self-Attention mechanism calculate query, key, and value vectors?",
                "category": "Deep Learning & NLP",
                "difficulty": "Hard",
                "keywords": ["transformer", "self-attention", "Q K V", "softmax", "multi-head", "embedding", "positional encoding"],
                "model_answer": "Transformers replace recurrence with self-attention. Input embeddings are projected into Query (Q), Key (K), and Value (V) matrices. Attention weights are computed as Softmax((Q * K^T) / sqrt(d_k)) * V. Multi-head attention allows the model to jointly attend to information from different representation subspaces."
            },
            {
                "question": "How do Retrieval-Augmented Generation (RAG) pipelines work, and how do you evaluate embedding quality and vector retrieval relevance?",
                "category": "Generative AI",
                "difficulty": "Hard",
                "keywords": ["RAG", "vector database", "embeddings", "cosine similarity", "chunking", "re-ranking", "hallucination"],
                "model_answer": "RAG enhances LLM responses by retrieving relevant document chunks from a vector database using semantic embedding search (e.g. cosine similarity). Quality is evaluated using metrics like Context Precision, Recall, Faithfulness, and Answer Relevance."
            },
            {
                "question": "What is Vanishing/Exploding Gradient problem in Deep Neural Networks, and how do activation functions (ReLU) and Residual Connections (ResNet) solve it?",
                "category": "Deep Learning Internals",
                "difficulty": "Hard",
                "keywords": ["vanishing gradient", "backpropagation", "ReLU", "ResNet", "skip connection", "batch normalization"],
                "model_answer": "During backpropagation through many layers, gradients multiplied repeatedly can vanish to zero or explode to infinity. ReLU maintains a constant derivative of 1 for positive inputs, preventing vanishing. ResNet skip connections allow gradients to flow directly back through identity shortcuts."
            }
        ],
        "HR": [
            {
                "question": "How do you explain complex Machine Learning model decisions and predictions to non-technical stakeholders or business leaders?",
                "category": "Communication & Business",
                "difficulty": "Medium",
                "keywords": ["explainability", "SHAP", "LIME", "business impact", "metrics", "visualizations", "simplification"],
                "model_answer": "Focus on business outcomes and intuitive analogies rather than mathematical formulas. Use explainable AI frameworks like SHAP or feature importance graphs to show which drivers influenced outcomes."
            }
        ]
    }
}

def call_gemini_api(prompt_text):
    """
    Sends a prompt request to the Google Gemini API if GEMINI_API_KEY is configured.
    """
    api_key = os.environ.get('GEMINI_API_KEY') or getattr(Config, 'GEMINI_API_KEY', '')
    if not api_key:
        return None
    
    models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash-latest", "gemini-1.5-pro"]
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": prompt_text}]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "responseMimeType": "application/json"
        }
    }

    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                text = data['candidates'][0]['content']['parts'][0]['text']
                return text
        except Exception as e:
            continue

    return None


def generate_questions_with_gemini(job_role, interview_type, experience_level, total_questions=5):
    prompt = f"""Generate exactly {total_questions} {interview_type} interview questions for a candidate applying for '{job_role}' at '{experience_level}' experience level.

Return ONLY a JSON array of objects matching this exact structure:
[
  {{
    "question_number": 1,
    "question_text": "Detailed technical or behavioral question string",
    "category": "Topic Category",
    "difficulty": "Easy|Medium|Hard",
    "keywords": ["keyword1", "keyword2", "keyword3"],
    "model_answer": "Comprehensive ideal answer explaining concepts clearly"
  }}
]
"""
    raw_response = call_gemini_api(prompt)
    if raw_response:
        try:
            questions = json.loads(raw_response)
            if isinstance(questions, list) and len(questions) > 0:
                for idx, q in enumerate(questions, start=1):
                    q['question_number'] = idx
                return questions
        except Exception as e:
            print(f"Error parsing Gemini generated questions: {e}")
    return None

def evaluate_answer_with_gemini(question_text, candidate_answer, keywords, model_answer, job_role="Python Developer"):
    prompt = f"""You are a senior technical interviewer evaluating a candidate for '{job_role}'.

Question: "{question_text}"
Candidate's Answer: "{candidate_answer}"
Model Answer Reference: "{model_answer}"
Key technical concepts/keywords expected: {keywords}

Evaluate the response and return ONLY a JSON object with this structure:
{{
  "technical_score": <float 0-100>,
  "communication_score": <float 0-100>,
  "problem_solving_score": <float 0-100>,
  "overall_score": <float 0-100>,
  "ai_feedback": "<constructive evaluation 2-3 sentences>",
  "missing_key_points": "<missing keywords or concepts>",
  "model_answer": "{model_answer}"
}}
"""
    raw_response = call_gemini_api(prompt)
    if raw_response:
        try:
            res = json.loads(raw_response)
            if isinstance(res, dict) and 'overall_score' in res:
                res['technical_score'] = round(float(res.get('technical_score', 70)), 1)
                res['communication_score'] = round(float(res.get('communication_score', 70)), 1)
                res['problem_solving_score'] = round(float(res.get('problem_solving_score', 70)), 1)
                res['overall_score'] = round(float(res.get('overall_score', 70)), 1)
                return res
        except Exception as e:
            print(f"Error parsing Gemini evaluation: {e}")
    return None

def generate_questions_for_session(job_role, interview_type, experience_level, total_questions=5):
    """
    Generates a set of structured interview questions for a session.
    Tries live Gemini API first if configured, with offline fallback.
    """
    # 1. Try Live Gemini API Generation
    gemini_questions = generate_questions_with_gemini(job_role, interview_type, experience_level, total_questions)
    if gemini_questions:
        return gemini_questions

    # 2. Offline Fallback using Preset Question Bank
    role_bank = QUESTION_BANKS.get(job_role, QUESTION_BANKS["Python Developer"])
    type_questions = role_bank.get(interview_type, role_bank.get("Technical", []))
    
    # If not enough questions in exact category, supplement with fallback defaults
    questions_list = list(type_questions)
    
    if len(questions_list) < total_questions:
        # Add generic relevant questions
        generic_defaults = [
            {
                "question": f"What design patterns or architectural principles do you apply most frequently when building scalable applications as a {job_role}?",
                "category": "Architecture & Design",
                "difficulty": experience_level,
                "keywords": ["SOLID", "DRY", "modular", "microservices", "clean architecture", "design patterns"],
                "model_answer": "Key principles include SOLID design principles, modularity, DRY (Don't Repeat Yourself), and clean separation of concerns. Choosing appropriate design patterns like Factory, Singleton, or Dependency Injection based on task complexity."
            },
            {
                "question": f"Walk me through your process for performing code reviews and maintaining technical documentation for your team.",
                "category": "Collaboration & Standards",
                "difficulty": "Medium",
                "keywords": ["code review", "documentation", "pull request", "git", "standards", "constructive feedback"],
                "model_answer": "Thorough code reviews focus on logic accuracy, readability, security, unit test coverage, and performance. Clear PR descriptions and updating documentation alongside code changes."
            },
            {
                "question": f"Describe a situation where you had to optimize performance or refactor a bottlenecked system under tight deadlines.",
                "category": "Optimization & Problem Solving",
                "difficulty": "Hard",
                "keywords": ["profiling", "bottleneck", "caching", "optimization", "metrics", "refactoring"],
                "model_answer": "Profiling the application first to pinpoint bottlenecks (e.g. slow database queries, memory leaks), implementing caching strategies, optimizing data structures, and measuring performance gains before and after."
            }
        ]
        questions_list.extend(generic_defaults)
        
    random.shuffle(questions_list)
    selected = questions_list[:total_questions]
    
    formatted_questions = []
    for idx, q in enumerate(selected, start=1):
        formatted_questions.append({
            "question_number": idx,
            "question_text": q["question"],
            "category": q.get("category", "General"),
            "difficulty": q.get("difficulty", "Medium"),
            "keywords": q.get("keywords", []),
            "model_answer": q.get("model_answer", "")
        })
    return formatted_questions

def evaluate_answer(question_text, candidate_answer, keywords, model_answer, job_role="Python Developer"):
    """
    Evaluates candidate's answer using Gemini API (if available) or rule-based heuristics.
    Returns scoring breakdown (0-100), AI feedback, model answer, and missing points.
    """
    if not candidate_answer or len(candidate_answer.strip()) < 10:
        return {
            "technical_score": 15.0,
            "communication_score": 20.0,
            "problem_solving_score": 15.0,
            "overall_score": 16.7,
            "ai_feedback": "The answer was extremely brief or empty. Try providing a structured response explaining concepts, examples, and trade-offs.",
            "missing_key_points": ", ".join(keywords[:5]) if keywords else "Core technical concepts and real-world application examples.",
            "model_answer": model_answer
        }

    # Try Live Gemini Evaluation
    gemini_eval = evaluate_answer_with_gemini(question_text, candidate_answer, keywords, model_answer, job_role)
    if gemini_eval:
        return gemini_eval

        
    answer_lower = candidate_answer.lower()
    
    # 1. Technical Keyword Analysis
    matched_keywords = [kw for kw in keywords if kw.lower() in answer_lower]
    keyword_coverage = (len(matched_keywords) / max(len(keywords), 1)) * 100
    
    # 2. Length & Structural Depth
    word_count = len(answer_lower.split())
    if word_count > 120:
        depth_score = 95
    elif word_count > 70:
        depth_score = 85
    elif word_count > 40:
        depth_score = 70
    elif word_count > 20:
        depth_score = 55
    else:
        depth_score = 35
        
    # 3. Technical Score calculation
    tech_score = round(min(100, (keyword_coverage * 0.65) + (depth_score * 0.35) + random.uniform(2, 6)), 1)
    
    # 4. Communication Score calculation (clarity, transition words, structure)
    clarity_indicators = ["because", "for example", "firstly", "secondly", "in contrast", "therefore", "such as", "however", "utilizing"]
    clarity_matches = sum(1 for c in clarity_indicators if c in answer_lower)
    comm_score = round(min(100, 60 + (clarity_matches * 8) + (min(word_count, 100) * 0.3)), 1)
    
    # 5. Problem Solving Score
    ps_score = round(min(100, (tech_score * 0.5) + (comm_score * 0.3) + (depth_score * 0.2)), 1)
    
    # Overall Score
    overall = round((tech_score * 0.5) + (comm_score * 0.25) + (ps_score * 0.25), 1)
    
    # Missing points calculation
    missing_kw = [kw for kw in keywords if kw.lower() not in answer_lower]
    missing_str = ", ".join(missing_kw) if missing_kw else "None! You covered all essential technical keywords."
    
    # AI Feedback composition
    if overall >= 85:
        feedback = f"Excellent answer! You demonstrated strong technical depth in {job_role} concepts. Your explanation was clear and structured effectively."
    elif overall >= 70:
        feedback = f"Good technical response! You covered key concepts well. To reach an top-tier score, consider expanding on performance trade-offs and edge cases."
    elif overall >= 55:
        feedback = f"Satisfactory start, but lacks technical depth. Try including specific terms such as {missing_str} and giving concrete code or architectural examples."
    else:
        feedback = f"Needs improvement. The response is missing several core concepts. Review the model answer below and focus on explaining the 'how' and 'why'."
        
    return {
        "technical_score": tech_score,
        "communication_score": comm_score,
        "problem_solving_score": ps_score,
        "overall_score": overall,
        "ai_feedback": feedback,
        "missing_key_points": missing_str,
        "model_answer": model_answer
    }

def generate_session_summary(questions_eval_data):
    """
    Computes overall session statistics and personalized improvement recommendations.
    """
    if not questions_eval_data:
        return {
            "overall_score": 0,
            "technical_score": 0,
            "communication_score": 0,
            "problem_solving_score": 0,
            "summary_feedback": "No questions answered.",
            "strengths": "N/A",
            "areas_for_improvement": "Complete an interview session to get feedback."
        }
        
    avg_overall = sum(q['overall_score'] for q in questions_eval_data) / len(questions_eval_data)
    avg_tech = sum(q['technical_score'] for q in questions_eval_data) / len(questions_eval_data)
    avg_comm = sum(q['communication_score'] for q in questions_eval_data) / len(questions_eval_data)
    avg_ps = sum(q['problem_solving_score'] for q in questions_eval_data) / len(questions_eval_data)
    
    strengths_list = []
    improvements_list = []
    
    if avg_tech >= 75:
        strengths_list.append("Solid technical terminology & conceptual understanding")
    else:
        improvements_list.append("Deepen core domain knowledge and syntax mechanisms")
        
    if avg_comm >= 75:
        strengths_list.append("Clear articulation and structured response style")
    else:
        improvements_list.append("Use structured frameworks (e.g. STAR method) and clear transition phrases")
        
    if avg_ps >= 75:
        strengths_list.append("Strong analytical reasoning and edge-case awareness")
    else:
        improvements_list.append("Highlight performance trade-offs and real-world system impacts")
        
    if avg_overall >= 80:
        summary_text = "Exceptional interview performance! You are well-prepared for technical and behavioral interviews at top-tier companies."
    elif avg_overall >= 65:
        summary_text = "Good overall performance! With focused practice on your weaker topics, you will be interview-ready."
    else:
        summary_text = "Fundamental concepts require review. Focus on practicing detailed answers with concrete code/architecture examples."
        
    return {
        "overall_score": round(avg_overall, 1),
        "technical_score": round(avg_tech, 1),
        "communication_score": round(avg_comm, 1),
        "problem_solving_score": round(avg_ps, 1),
        "summary_feedback": summary_text,
        "strengths": " • " + "\n • ".join(strengths_list) if strengths_list else " • Good effort and willingness to engage",
        "areas_for_improvement": " • " + "\n • ".join(improvements_list) if improvements_list else " • Continue practicing under timed conditions"
    }
