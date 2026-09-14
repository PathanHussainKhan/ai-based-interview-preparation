/**
 * AI Interview Room Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    const sessionMeta = document.getElementById('session-metadata');
    if (!sessionMeta) return;

    const sessionId = sessionMeta.getAttribute('data-session-id');
    let sessionData = null;
    let questions = [];
    let currentIndex = 0;
    let timerInterval = null;
    let secondsSpent = 0;

    // Elements
    const questionNumEl = document.getElementById('q-number');
    const totalQEl = document.getElementById('total-q');
    const categoryBadgeEl = document.getElementById('category-badge');
    const difficultyBadgeEl = document.getElementById('difficulty-badge');
    const questionTextEl = document.getElementById('question-text');
    const answerInputEl = document.getElementById('answer-input');
    const timerEl = document.getElementById('timer-display');
    const btnMic = document.getElementById('btn-mic');
    const btnSpeakQuestion = document.getElementById('btn-speak-question');
    const btnSubmitAnswer = document.getElementById('btn-submit-answer');
    const btnNext = document.getElementById('btn-next');
    const btnPrev = document.getElementById('btn-prev');
    const btnFinish = document.getElementById('btn-finish');
    const feedbackCard = document.getElementById('feedback-card');

    // Camera video toggle elements
    const btnToggleWebcam = document.getElementById('btn-toggle-webcam');
    const webcamVideo = document.getElementById('webcam-video');
    const webcamPlaceholder = document.getElementById('webcam-placeholder');
    let webcamStream = null;

    // Fetch Session Data
    fetch(`/api/session/${sessionId}`)
        .then(res => res.json())
        .then(data => {
            sessionData = data.session;
            questions = data.questions;
            totalQEl.textContent = questions.length;
            renderQuestion(currentIndex);
            startTimer();
        })
        .catch(err => console.error("Error loading session:", err));

    function renderQuestion(index) {
        if (index < 0 || index >= questions.length) return;

        currentIndex = index;
        const q = questions[currentIndex];

        questionNumEl.textContent = q.question_number;
        categoryBadgeEl.textContent = q.category;
        difficultyBadgeEl.textContent = q.difficulty;
        questionTextEl.textContent = q.question_text;
        answerInputEl.value = q.candidate_answer || "";

        // Reset Question Timer
        secondsSpent = q.time_taken_seconds || 0;
        updateTimerDisplay();

        // Hide feedback card by default unless already evaluated
        if (q.candidate_answer && q.ai_feedback) {
            showFeedbackCard(q);
        } else {
            feedbackCard.style.display = 'none';
        }

        // Navigation button states
        btnPrev.disabled = currentIndex === 0;
        if (currentIndex === questions.length - 1) {
            btnNext.style.display = 'none';
            btnFinish.style.display = 'inline-flex';
        } else {
            btnNext.style.display = 'inline-flex';
            btnFinish.style.display = 'none';
        }

        // Speak question automatically if AI voice option enabled
        setAvatarSpeaking(false);
    }

    function startTimer() {
        if (timerInterval) clearInterval(timerInterval);
        timerInterval = setInterval(() => {
            secondsSpent++;
            updateTimerDisplay();
        }, 1000);
    }

    function updateTimerDisplay() {
        const mins = Math.floor(secondsSpent / 60).toString().padStart(2, '0');
        const secs = (secondsSpent % 60).toString().padStart(2, '0');
        if (timerEl) timerEl.textContent = `${mins}:${secs}`;
    }

    // AI Avatar Voice Speak Question
    if (btnSpeakQuestion) {
        btnSpeakQuestion.addEventListener('click', () => {
            const textToSpeak = questions[currentIndex].question_text;
            setAvatarSpeaking(true);
            window.speechAssistant.speak(
                textToSpeak,
                () => setAvatarSpeaking(true),
                () => setAvatarSpeaking(false)
            );
        });
    }

    function setAvatarSpeaking(isSpeaking) {
        const avatarOrb = document.getElementById('avatar-orb');
        const waveBars = document.querySelectorAll('.wave-bar');
        if (avatarOrb) {
            if (isSpeaking) {
                avatarOrb.classList.add('speaking');
                waveBars.forEach(bar => bar.classList.add('active'));
            } else {
                avatarOrb.classList.remove('speaking');
                waveBars.forEach(bar => bar.classList.remove('active'));
            }
        }
    }

    // Speech Recognition (Mic toggle)
    if (btnMic) {
        btnMic.addEventListener('click', () => {
            if (window.speechAssistant.isListening) {
                window.speechAssistant.stopListening(isListening => {
                    btnMic.classList.remove('recording');
                });
            } else {
                window.speechAssistant.startListening(
                    (text) => {
                        answerInputEl.value += (answerInputEl.value ? " " : "") + text;
                    },
                    (isListening) => {
                        if (isListening) {
                            btnMic.classList.add('recording');
                        } else {
                            btnMic.classList.remove('recording');
                        }
                    }
                );
            }
        });
    }

    // Camera Feed Toggle
    if (btnToggleWebcam) {
        btnToggleWebcam.addEventListener('click', async () => {
            if (webcamStream) {
                webcamStream.getTracks().forEach(track => track.stop());
                webcamStream = null;
                webcamVideo.style.display = 'none';
                webcamPlaceholder.style.display = 'flex';
                btnToggleWebcam.innerHTML = '<i class="fas fa-video"></i> Turn Camera On';
            } else {
                try {
                    webcamStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
                    webcamVideo.srcObject = webcamStream;
                    webcamVideo.style.display = 'block';
                    webcamPlaceholder.style.display = 'none';
                    btnToggleWebcam.innerHTML = '<i class="fas fa-video-slash"></i> Turn Camera Off';
                } catch (err) {
                    alert("Unable to access camera: " + err.message);
                }
            }
        });
    }

    // Submit Answer & Evaluate with AI
    if (btnSubmitAnswer) {
        btnSubmitAnswer.addEventListener('click', () => {
            const currentQ = questions[currentIndex];
            const answerText = answerInputEl.value.strip ? answerInputEl.value.strip() : answerInputEl.value;

            if (!answerText) {
                alert("Please type or speak an answer before submitting.");
                return;
            }

            btnSubmitAnswer.disabled = true;
            btnSubmitAnswer.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Evaluating...';

            fetch('/api/submit_answer', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question_id: currentQ.id,
                    candidate_answer: answerText,
                    time_taken_seconds: secondsSpent
                })
            })
            .then(res => res.json())
            .then(data => {
                btnSubmitAnswer.disabled = false;
                btnSubmitAnswer.innerHTML = '<i class="fas fa-paper-plane"></i> Submit & Grade';

                if (data.status === 'success') {
                    // Update local question data
                    questions[currentIndex] = data.question;
                    showFeedbackCard(data.question);
                }
            })
            .catch(err => {
                btnSubmitAnswer.disabled = false;
                btnSubmitAnswer.innerHTML = '<i class="fas fa-paper-plane"></i> Submit & Grade';
                console.error("Evaluation error:", err);
            });
        });
    }

    function showFeedbackCard(q) {
        feedbackCard.style.display = 'block';
        document.getElementById('fb-overall-score').textContent = q.overall_score;
        document.getElementById('fb-tech-score').textContent = q.technical_score + "%";
        document.getElementById('fb-comm-score').textContent = q.communication_score + "%";
        document.getElementById('fb-ps-score').textContent = q.problem_solving_score + "%";
        document.getElementById('fb-text').textContent = q.ai_feedback;
        document.getElementById('fb-missing').textContent = q.missing_key_points || "None!";
        document.getElementById('fb-model-answer').textContent = q.model_answer || "N/A";
    }

    // Navigation Next / Prev / Finish
    if (btnNext) {
        btnNext.addEventListener('click', () => {
            if (currentIndex < questions.length - 1) {
                renderQuestion(currentIndex + 1);
            }
        });
    }

    if (btnPrev) {
        btnPrev.addEventListener('click', () => {
            if (currentIndex > 0) {
                renderQuestion(currentIndex - 1);
            }
        });
    }

    if (btnFinish) {
        btnFinish.addEventListener('click', () => {
            btnFinish.disabled = true;
            btnFinish.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Finalizing Session...';

            fetch('/api/finish_interview', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: sessionId })
            })
            .then(res => res.json())
            .then(data => {
                if (data.status === 'success') {
                    window.location.href = data.report_url;
                }
            })
            .catch(err => {
                btnFinish.disabled = false;
                btnFinish.innerHTML = '<i class="fas fa-check-circle"></i> Finish Interview';
                console.error("Error finalizing:", err);
            });
        });
    }
});
