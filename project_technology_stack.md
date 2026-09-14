# AI Interview Preparation System
## Project Technology Stack & Architecture Specification

---

### 1. Backend & Server Core
* **Python 3.12**: Primary backend programming language.
* **Flask Web Framework**: Handles HTTP request routing, session management, template context processors, and WSGI pipeline.
* **Flask-SQLAlchemy / SQLAlchemy 2.0**: Object-Relational Mapping (ORM) database abstraction layer.
* **SQLite & PyMySQL**: Dual database engine architecture with automated zero-config fallback to embedded SQLite (`interview_prep.db`).

### 2. AI & Natural Language Processing Engine
* **Google Gemini API**: Multi-model REST API integration (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-pro`) for dynamic questions & evaluations.
* **Dynamic Question Generator**: Generates customized interview questions tailored for any job role, interview type, and experience level.
* **Live AI Answer Evaluator**: Scores technical accuracy, communication clarity, problem-solving reasoning, and identifies missing concepts.
* **Offline Heuristic AI Engine**: Built-in fallback analyzing keyword density, structural length depth, and STAR behavioral framework.

### 3. Frontend & User Interface Architecture
* **HTML5 & Jinja2 Templates**: Server-rendered modular templates with layout inheritance (`base.html`, `setup.html`, `interview.html`, `report.html`, `dashboard.html`).
* **Vanilla CSS3 Design System**: Modern dark-mode UI with glassmorphism, HSL color tokens, micro-animations, and responsive layouts.
* **JavaScript (Vanilla ES6)**: Client-side interview room controller, timer countdowns, dynamic fetch API calls, and TTS voice synthesis.
* **Chart.js & FontAwesome 6**: Performance visualizer for candidate score trend tracking and vector iconography.

### 4. Security & Authentication
* **Werkzeug Security**: Password hashing with PBKDF2/SHA256 algorithms.
* **Flask Cookie Sessions**: Cryptographically signed cookie-based session protection.

### 5. REST API & Testing Infrastructure
* **Extended REST APIs**: `/api/health`, `/api/questions/bank`, `/api/generate_question`, `/api/evaluate_answer`, `/api/quick_prep`, `/api/session/<id>/export`.
* **Automated Verification**: Full unit test suite (`test_app.py`) and live endpoint verification runner (`check_apis.py`).
