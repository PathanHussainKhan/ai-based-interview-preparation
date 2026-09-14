# 🤖 PrepAI - AI Interview Preparation System

A full-stack, AI-powered mock interview and technical practice platform built with Python, Flask, Flask-SQLAlchemy, and Google Gemini API.

---

## ✨ Features

- **🧠 Live AI Interview Engine**: Generates tailored technical and behavioral interview questions based on job role, interview type, and experience level.
- **📊 3-Dimension Score Evaluation**: Evaluates candidate answers across **Technical Accuracy**, **Communication Clarity**, and **Problem Solving Reasoning**.
- **⚡ Dual AI Support**: Integrated with Google Gemini API (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-pro`) with fallback to built-in offline question banks.
- **💾 Automatic Database Fallback**: Primary MySQL database support with automatic zero-config fallback to embedded SQLite (`interview_prep.db`).
- **🌐 Extended REST API Suite**: Full developer API endpoints for health status, on-demand question generation, standalone answer evaluation, and JSON report export.
- **📈 Candidate Analytics Dashboard**: Interactive Chart.js score tracking over time and candidate progress metrics.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12, Flask, Flask-SQLAlchemy, PyMySQL, SQLite
- **AI Engine**: Google Gemini API REST client & Rule-based heuristic analyzer
- **Frontend**: HTML5, Jinja2 Templates, Vanilla CSS3 (Glassmorphism Dark Mode), ES6 JS, Chart.js, FontAwesome 6
- **Security**: Werkzeug Security password hashing, encrypted cookie session management

---

## 🚀 Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-interview-system.git
cd ai-interview-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration (`.env`)
Create a `.env` file in the root directory:
```env
SECRET_KEY=ai-interview-prep-secret-key-2026-hyper-secure
GEMINI_API_KEY=your_gemini_api_key_here

# Optional MySQL connection parameters
MYSQL_USER=root
MYSQL_PASSWORD=root
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=ai_interview_db
```

### 4. Run the Application
```bash
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

---

## 📡 REST API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health check providing DB & Gemini API status |
| `GET` | `/api/questions/bank` | Overview of available roles, question categories & counts |
| `POST` | `/api/generate_question` | Generate questions on demand for any job role & level |
| `POST` | `/api/evaluate_answer` | Standalone technical answer evaluation endpoint |
| `POST` | `/api/quick_prep` | Instant single-question interview challenge |
| `GET` | `/api/session/<id>/export` | Export completed interview session results as JSON |

---

## 🧪 Testing

Run the automated unit test suite:
```bash
python test_app.py
```

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
