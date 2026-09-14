/**
 * Web Speech API Integration Module
 * Handles Text-to-Speech (AI Voice) & Speech-to-Text (Mic Input)
 */

class SpeechAssistant {
    constructor() {
        this.synth = window.speechSynthesis;
        this.recognition = null;
        this.isListening = false;
        this.initRecognition();
    }

    initRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = true;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';
        } else {
            console.warn("Web Speech API SpeechRecognition is not supported in this browser.");
        }
    }

    speak(text, onStartCallback, onEndCallback) {
        if (!this.synth) return;

        // Cancel existing speech
        this.synth.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.lang = 'en-US';

        // Select a natural voice if available
        const voices = this.synth.getVoices();
        const preferredVoice = voices.find(v => v.name.includes('Google') || v.name.includes('Natural') || v.name.includes('Samantha') || v.name.includes('David'));
        if (preferredVoice) {
            utterance.voice = preferredVoice;
        }

        utterance.onstart = () => {
            if (onStartCallback) onStartCallback();
        };

        utterance.onend = () => {
            if (onEndCallback) onEndCallback();
        };

        utterance.onerror = (err) => {
            console.error("SpeechSynthesis error:", err);
            if (onEndCallback) onEndCallback();
        };

        this.synth.speak(utterance);
    }

    stopSpeaking() {
        if (this.synth) {
            this.synth.cancel();
        }
    }

    startListening(onTranscriptCallback, onStateChangeCallback) {
        if (!this.recognition) {
            alert("Speech Recognition is not supported in your browser. Please use Google Chrome or Microsoft Edge.");
            return;
        }

        if (this.isListening) return;

        this.isListening = true;
        if (onStateChangeCallback) onStateChangeCallback(true);

        this.recognition.onresult = (event) => {
            let finalTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript;
                }
            }
            if (finalTranscript && onTranscriptCallback) {
                onTranscriptCallback(finalTranscript);
            }
        };

        this.recognition.onerror = (event) => {
            console.error("Speech Recognition error:", event.error);
            this.stopListening(onStateChangeCallback);
        };

        this.recognition.onend = () => {
            if (this.isListening) {
                // Restart if continuous listening flag is true
                try {
                    this.recognition.start();
                } catch (e) {
                    this.stopListening(onStateChangeCallback);
                }
            } else {
                if (onStateChangeCallback) onStateChangeCallback(false);
            }
        };

        try {
            this.recognition.start();
        } catch (e) {
            console.error("Failed to start speech recognition", e);
        }
    }

    stopListening(onStateChangeCallback) {
        this.isListening = false;
        if (this.recognition) {
            this.recognition.stop();
        }
        if (onStateChangeCallback) onStateChangeCallback(false);
    }
}

// Global instance
window.speechAssistant = new SpeechAssistant();
