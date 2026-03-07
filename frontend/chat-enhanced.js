// Enhanced Chat AI Assistant JavaScript
// Multi-agent coordination and intelligent conversation management

let chatHistory = [];
let isProcessing = false;

document.addEventListener('DOMContentLoaded', () => {
    initializeChatInterface();
});

function initializeChatInterface() {
    // Add enhanced chat functionality
    const chatInput = document.querySelector('#hub-text');
    const sendButton = document.querySelector('#hub-send');
    const chatResult = document.querySelector('#hub-result');

    if (chatInput && sendButton) {
        // Enhanced send functionality
        sendButton.addEventListener('click', () => {
            handleChatQuery();
        });

        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleChatQuery();
            }
        });
    }
}

async function handleChatQuery() {
    if (isProcessing) return;
    
    const input = document.querySelector('#hub-text');
    const resultDiv = document.querySelector('#hub-result');
    const sendButton = document.querySelector('#hub-send');
    
    const query = input.value.trim();
    if (!query) return;

    isProcessing = true;
    input.disabled = true;
    sendButton.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
    
    // Show processing state
    resultDiv.style.display = 'block';
    resultDiv.querySelector('.agent-response div:last-child').innerHTML = 
        '<i class="fa-solid fa-brain" style="color: var(--primary); margin-right: 0.5rem; animation: pulse-status 1s infinite;"></i>Analyzing query and routing to optimal agent...';

    try {
        // Route to chat orchestrator
        const response = await fetch('/chat/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `query=${encodeURIComponent(query)}&farmer_id=demo_farmer`
        });

        const result = await response.json();
        
        // Add to chat history
        chatHistory.push({
            query: query,
            response: result.response,
            timestamp: new Date().toLocaleTimeString()
        });

        // Display enhanced result
        displayChatResult(result.response);
        
        // Clear input
        input.value = '';
        
        // Update status indicator
        updateAgentStatus();

    } catch (error) {
        console.error('Chat error:', error);
        resultDiv.querySelector('.agent-response div:last-child').innerHTML = 
            '<i class="fa-solid fa-exclamation-triangle" style="color: #ef4444; margin-right: 0.5rem;"></i>Connection error. Please try again.';
    } finally {
        isProcessing = false;
        input.disabled = false;
        sendButton.innerHTML = '<i class="fa-solid fa-paper-plane"></i>';
    }
}

function displayChatResult(response) {
    const resultDiv = document.querySelector('#hub-result');
    const contentDiv = resultDiv.querySelector('.agent-response div:last-child');
    
    // Enhanced formatting for different agent responses
    let formattedResponse = response;
    
    // Detect which agent responded and add appropriate styling
    if (response.includes('Broker') || response.includes('price') || response.includes('market')) {
        formattedResponse = `<i class="fa-solid fa-handshake" style="color: var(--primary); margin-right: 0.5rem;"></i>${response}`;
    } else if (response.includes('Sentinel') || response.includes('disease') || response.includes('vision')) {
        formattedResponse = `<i class="fa-solid fa-eye" style="color: var(--primary); margin-right: 0.5rem;"></i>${response}`;
    } else if (response.includes('Trust') || response.includes('credit') || response.includes('blockchain')) {
        formattedResponse = `<i class="fa-solid fa-shield-halved" style="color: var(--primary); margin-right: 0.5rem;"></i>${response}`;
    } else if (response.includes('Impact') || response.includes('SDG') || response.includes('carbon')) {
        formattedResponse = `<i class="fa-solid fa-earth-africa" style="color: var(--primary); margin-right: 0.5rem;"></i>${response}`;
    } else {
        formattedResponse = `<i class="fa-solid fa-brain" style="color: var(--primary); margin-right: 0.5rem;"></i>${response}`;
    }
    
    contentDiv.innerHTML = formattedResponse;
    
    // Add timestamp
    const timestamp = document.createElement('div');
    timestamp.style.cssText = 'margin-top: 0.5rem; font-size: 0.7rem; color: var(--text-dim); text-align: right;';
    timestamp.textContent = `Response at ${new Date().toLocaleTimeString()}`;
    contentDiv.appendChild(timestamp);
}

function clearChatHistory() {
    chatHistory = [];
    const resultDiv = document.querySelector('#hub-result');
    if (resultDiv) {
        resultDiv.style.display = 'none';
    }
    console.log('Chat history cleared');
}

function updateAgentStatus() {
    // No-op: agent status panel removed
}