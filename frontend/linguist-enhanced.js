// Enhanced Linguist Hub JavaScript
// Professional voice recording and bilingual agricultural intelligence

let isRecording = false;
let mediaRecorder = null;
let sessionHistory = {};

document.addEventListener('DOMContentLoaded', () => {
    initializeLinguistInterface();
});

function initializeLinguistInterface() {
    const voiceButton = document.getElementById('voice-toggle');
    const textInput = document.getElementById('hub-text');
    const sendButton = document.getElementById('hub-send');

    // Enhanced voice recording
    if (voiceButton) {
        voiceButton.addEventListener('click', toggleVoiceRecording);
    }

    // Enhanced text query
    if (textInput && sendButton) {
        sendButton.addEventListener('click', handleTextQuery);
        textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleTextQuery();
            }
        });
    }
}

async function toggleVoiceRecording() {
    const voiceButton = document.getElementById('voice-toggle');
    
    if (!isRecording) {
        try {
            // Request microphone permission
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Start recording
            mediaRecorder = new MediaRecorder(stream);
            const audioChunks = [];

            mediaRecorder.addEventListener('dataavailable', (event) => {
                audioChunks.push(event.data);
            });

            mediaRecorder.addEventListener('stop', async () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                await processVoiceRecording(audioBlob);
                
                // Stop all tracks
                stream.getTracks().forEach(track => track.stop());
            });

            mediaRecorder.start();
            isRecording = true;
            
            // Update button state
            voiceButton.innerHTML = '<i class="fa-solid fa-stop"></i>';
            voiceButton.style.background = '#ef4444';
            voiceButton.title = 'Stop Recording';
            
            // Add visual feedback
            voiceButton.style.animation = 'pulse-status 1s infinite';
            
        } catch (error) {
            console.error('Microphone access error:', error);
            alert('Microphone access required for voice recording. Please allow microphone permissions.');
        }
    } else {
        // Stop recording
        if (mediaRecorder && mediaRecorder.state === 'recording') {
            mediaRecorder.stop();
        }
        isRecording = false;
        
        // Reset button state
        voiceButton.innerHTML = '<i class="fa-solid fa-microphone"></i>';
        voiceButton.style.background = 'var(--gradient)';
        voiceButton.style.animation = 'none';
        voiceButton.title = 'Start Voice Recording';
    }
}

async function processVoiceRecording(audioBlob) {
    const resultDiv = document.getElementById('hub-result');
    resultDiv.style.display = 'block';
    resultDiv.querySelector('div:last-child').innerHTML = 
        '<i class="fa-solid fa-microphone" style="color: var(--primary); margin-right: 0.5rem; animation: pulse-status 1s infinite;"></i>Processing voice recording...';

    try {
        // Create FormData for file upload
        const formData = new FormData();
        formData.append('file', audioBlob, 'voice-recording.wav');
        formData.append('lang', 'Luganda');
        formData.append('session_id', 'demo_session');

        // Send to backend for transcription and processing
        const response = await fetch('/linguist/voice-note', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        
        // Display transcription and results
        displayLinguistResult(result);

    } catch (error) {
        console.error('Voice processing error:', error);
        resultDiv.querySelector('div:last-child').innerHTML = 
            '<i class="fa-solid fa-exclamation-triangle" style="color: #ef4444; margin-right: 0.5rem;"></i>Voice processing failed. Please try again.';
    }
}

async function handleTextQuery() {
    const textInput = document.getElementById('hub-text');
    const resultDiv = document.getElementById('hub-result');
    const sendButton = document.getElementById('hub-send');
    
    const query = textInput.value.trim();
    if (!query) return;

    // Show processing state
    sendButton.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
    resultDiv.style.display = 'block';
    resultDiv.querySelector('div:last-child').innerHTML = 
        '<i class="fa-solid fa-brain" style="color: var(--primary); margin-right: 0.5rem; animation: pulse-status 1s infinite;"></i>Processing linguistic analysis...';

    try {
        // Send to linguist agent
        const response = await fetch('/linguist/text-query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `query=${encodeURIComponent(query)}&session_id=demo_session`
        });

        const result = await response.json();
        
        // Display results
        displayLinguistResult(result);
        
        // Clear input
        textInput.value = '';

    } catch (error) {
        console.error('Text query error:', error);
        resultDiv.querySelector('div:last-child').innerHTML = 
            '<i class="fa-solid fa-exclamation-triangle" style="color: #ef4444; margin-right: 0.5rem;"></i>Processing failed. Please try again.';
    } finally {
        sendButton.innerHTML = '<i class="fa-solid fa-paper-plane"></i>';
    }
}

function displayLinguistResult(result) {
    const resultDiv = document.getElementById('hub-result');
    const contentDiv = resultDiv.querySelector('div:last-child');
    
    let content = '';
    
    // Show transcription if available
    if (result.transcription) {
        content += `<div style="margin-bottom: 1rem; padding: 0.8rem; background: rgba(0, 255, 204, 0.05); border-radius: 8px; border-left: 3px solid var(--primary);">
            <strong style="color: var(--primary);">Transcription:</strong><br>
            "${result.transcription}"
        </div>`;
    }
    
    // Show linguistic analysis
    if (result.results) {
        const analysis = result.results;
        content += `
            <div style="margin-bottom: 0.8rem;">
                <strong style="color: var(--primary);">Language Detected:</strong> ${analysis.language || 'Unknown'}
            </div>
            <div style="margin-bottom: 0.8rem;">
                <strong style="color: var(--primary);">Intent:</strong> ${analysis.intent || 'General'}
            </div>
            <div style="margin-bottom: 0.8rem;">
                <strong style="color: var(--primary);">Crop Context:</strong> ${analysis.crop || 'General Agriculture'}
            </div>
            <div style="margin-bottom: 0.8rem; padding: 1rem; background: rgba(255, 255, 255, 0.02); border-radius: 8px;">
                <strong style="color: var(--primary);">Agricultural Advice:</strong><br>
                ${analysis.response || 'No specific advice available.'}
            </div>
        `;
    }
    
    contentDiv.innerHTML = content;
    
    // Add timestamp
    const timestamp = document.createElement('div');
    timestamp.style.cssText = 'margin-top: 1rem; font-size: 0.7rem; color: var(--text-dim); text-align: right;';
    timestamp.textContent = `Processed at ${new Date().toLocaleTimeString()}`;
    contentDiv.appendChild(timestamp);
}

function clearSession() {
    sessionHistory = {};
    const resultDiv = document.getElementById('hub-result');
    if (resultDiv) {
        resultDiv.style.display = 'none';
    }
    console.log('Linguist session cleared');
}