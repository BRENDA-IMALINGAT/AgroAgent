document.addEventListener('DOMContentLoaded', () => {
    // Simulation data
    const activities = [
        { icon: '🌱', agent: 'Trust Agent', msg: 'On-chain identity verified for farmer: Musoke Peter', time: 'Just now' },
        { icon: '🌡️', agent: 'Sentinel Agent', msg: 'Field humidity warning in Plot C. Recommended irrigation: High.', time: '5 mins ago' },
        { icon: '📈', agent: 'Broker Agent', msg: 'Price signal detected: Coffee prices rose 5% in Nakasero.', time: '12 mins ago' }
    ];

    const logContainer = document.getElementById('activity-log');

    // Add simulated activities periodically
    function addActivity(item) {
        const div = document.createElement('div');
        div.className = 'activity-item';
        div.style.opacity = '0';
        div.style.transform = 'translateX(-20px)';
        div.innerHTML = `
            <span class="icon">${item.icon}</span>
            <div class="details">
                <p><strong>${item.agent}</strong>: ${item.msg}</p>
                <span class="time">${item.time}</span>
            </div>
        `;
        logContainer.prepend(div);

        // Simple animation
        setTimeout(() => {
            div.style.transition = 'all 0.5s ease';
            div.style.opacity = '1';
            div.style.transform = 'translateX(0)';
        }, 100);
    }

    // Initial injection
    setTimeout(() => {
        addActivity(activities[0]);
    }, 2000);

    // Interactive bar chart mock
    const bars = document.querySelectorAll('.bar');
    bars.forEach(bar => {
        bar.addEventListener('mouseenter', () => {
            bar.style.filter = 'brightness(1.2)';
            bar.style.boxShadow = '0 0 15px var(--primary-glow)';
        });
        bar.addEventListener('mouseleave', () => {
            bar.style.filter = 'brightness(1)';
            bar.style.boxShadow = 'none';
        });
    });

    // Navigation logic (View Switching)
    const navLinks = document.querySelectorAll('nav a');
    const views = document.querySelectorAll('.view');

    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const href = link.getAttribute('href');
            if (href.startsWith('#')) {
                e.preventDefault();
                const targetId = href.substring(1);

                // Switch views
                views.forEach(view => {
                    if (view.id === targetId) {
                        view.classList.add('active');
                    } else {
                        view.classList.remove('active');
                    }
                });

                // Update active state in sidebar
                navLinks.forEach(l => l.parentElement.classList.remove('active'));
                link.parentElement.classList.add('active');

                // Fix for Leaflet Map (refresh tiles when view becomes visible)
                if (targetId === 'sentinel-view') {
                    setTimeout(() => {
                        map.invalidateSize();
                    }, 200);
                }
            }
        });
    });

    // GIS Map Initialization (Leaflet)
    // Centered around a mock farm coordinate in Uganda (near Kampala)
    const map = L.map('map', {
        zoomControl: false,
        attributionControl: false
    }).setView([0.3476, 32.5825], 13);

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 19
    }).addTo(map);

    // Simulated Field Boundaries
    const farmBoundary = [
        [0.352, 32.580],
        [0.355, 32.585],
        [0.350, 32.588],
        [0.348, 32.582]
    ];

    L.polygon(farmBoundary, {
        color: '#00ffcc',
        fillColor: '#00ffcc',
        fillOpacity: 0.2,
        weight: 2
    }).addTo(map).bindPopup('<b>Plot A: Matooke</b><br>Health: 94% (NDVI: 0.72)');

    // Add disease heat map marker simulation
    L.circle([0.351, 32.584], {
        color: '#ff3e3e',
        fillColor: '#ff3e3e',
        fillOpacity: 0.5,
        radius: 50
    }).addTo(map).bindPopup('<b>Anomalous Zone</b><br>Risk: Banana Bacterial Wilt detected.');

    // --- SENTINEL AGENT: GIS & Vision ---
    const scanBtn = document.getElementById('btn-scan');
    let diseaseMarkers = [];

    if (scanBtn) {
        scanBtn.addEventListener('click', async () => {
            scanBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Neural Scanning...';
            addActivity({
                icon: '🛰️',
                agent: 'Sentinel Agent',
                msg: 'Acquiring Sentinel-2 L2A multispectral data...',
                time: 'Just now'
            });

            try {
                const formData = new FormData();
                const dummyImg = new Blob(["dummy image data"], { type: 'image/jpeg' });
                formData.append('file', dummyImg, 'field_scan.jpg');

                const response = await fetch(`${window.location.origin}/sentinel/detect`, {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();

                scanBtn.innerHTML = '<i class="fa-solid fa-satellite"></i> Start Neural Scan';

                // Visual Map Feedback: Add "detected" hotspots
                const hotspots = [
                    { lat: 0.349, lng: 32.585, type: 'danger', msg: 'Leaf Rust Outbreak' },
                    { lat: 0.346, lng: 32.582, type: 'warning', msg: 'Nutrient Deficiency' }
                ];

                hotspots.forEach(spot => {
                    const color = spot.type === 'danger' ? '#ef4444' : '#f59e0b';
                    const circle = L.circle([spot.lat, spot.lng], {
                        color: color,
                        fillColor: color,
                        fillOpacity: 0.5,
                        radius: 50
                    }).addTo(map).bindPopup(`<b>${spot.msg}</b><br>Detected via AI Vision`);
                    diseaseMarkers.push(circle);
                });

                addActivity({
                    icon: '🛰️',
                    agent: 'Sentinel Agent',
                    msg: 'Scan complete. 2 anomalies identified and mapped.',
                    time: 'Just now'
                });
            } catch (err) {
                scanBtn.innerHTML = '<i class="fa-solid fa-satellite"></i> Start Neural Scan';
            }
        });
    }

    // Layer Toggle Logic
    const diseaseToggle = document.getElementById('layer-disease');
    if (diseaseToggle) {
        diseaseToggle.addEventListener('change', (e) => {
            diseaseMarkers.forEach(marker => {
                if (e.target.checked) marker.addTo(map);
                else marker.remove();
            });
        });
    }

    // --- BROKER AGENT: Price Predictions ---
    const brokerBars = document.querySelectorAll('.bar');
    brokerBars.forEach(bar => {
        bar.addEventListener('click', async () => {
            const crop = bar.getAttribute('data-label');
            addActivity({
                icon: '📈',
                agent: 'Broker Agent',
                msg: `Analyzing market trends for ${crop}...`,
                time: 'Just now'
            });

            try {
                const response = await fetch(`${window.location.origin}/broker/predict?crop=${crop}`, { method: 'POST' });
                const data = await response.json();

                addActivity({
                    icon: '🤖',
                    agent: 'Broker Agent',
                    msg: `30-Day Forecast for ${crop}: ${data.prediction.predicted_price_30d} UGX.`,
                    time: 'Just now'
                });
            } catch (err) {
                console.error(err);
            }
        });
    });

    // --- BROKER AGENT: Inventory Sorting ---
    const inventoryBody = document.getElementById('broker-inventory-body');
    const sortSelect = document.getElementById('broker-sort');

    const inventoryData = [
        { name: 'Matooke', price: 2500, quantity: 12.5, trend: 'up' },
        { name: 'Maize', price: 1200, quantity: 45.0, trend: 'down' },
        { name: 'Beans', price: 3800, quantity: 8.2, trend: 'up' },
        { name: 'Coffee', price: 8500, quantity: 3.4, trend: 'up' },
        { name: 'Rice', price: 4200, quantity: 15.0, trend: 'down' }
    ];

    function renderInventory(data) {
        if (!inventoryBody) return;
        inventoryBody.innerHTML = '';
        data.forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.name}</td>
                <td>${item.price.toLocaleString()}</td>
                <td>${item.quantity}</td>
                <td><i class="fa-solid fa-arrow-trend-${item.trend} trend-${item.trend}"></i></td>
            `;
            inventoryBody.appendChild(row);
        });
    }

    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            const criteria = e.target.value;
            let sorted = [...inventoryData];
            if (criteria === 'price') {
                sorted.sort((a, b) => b.price - a.price);
            } else if (criteria === 'quantity') {
                sorted.sort((a, b) => b.quantity - a.quantity);
            } else {
                sorted.sort((a, b) => a.name.localeCompare(b.name));
            }
            renderInventory(sorted);
        });
    }

    // Initial render
    renderInventory(inventoryData);

    // --- BROKER AGENT: Negotiation History ---
    const dealsList = document.getElementById('broker-deals-list');
    const dealsFilter = document.getElementById('deals-filter');

    const dealsData = [
        { crop: 'Coffee Export', status: 'Completed', qty: '2.5', price: '8,500' },
        { crop: 'Maize Bulk', status: 'In Progress', qty: '15.0', price: '1,150' },
        { crop: 'Matooke Retail', status: 'Successful', qty: '0.8', price: '28,000' },
        { crop: 'Beans Supply', status: 'Failed', qty: '5.2', price: '3,200' }
    ];

    function renderDeals(data) {
        if (!dealsList) return;
        dealsList.innerHTML = '';
        data.forEach(deal => {
            const statusClass = deal.status.toLowerCase().replace(' ', '-');
            const card = document.createElement('div');
            card.className = 'deal-card glass';
            card.innerHTML = `
                <div class="deal-info">
                    <span class="crop">${deal.crop}</span>
                    <span class="status ${statusClass === 'completed' || statusClass === 'successful' ? 'success' : ''}">${deal.status}</span>
                </div>
                <div class="deal-stats">
                    <span>${deal.qty} Tons</span>
                    <span class="price">${deal.price} UGX/unit</span>
                </div>
            `;
            dealsList.appendChild(card);
        });
    }

    if (dealsFilter) {
        dealsFilter.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            const filtered = dealsData.filter(d => d.crop.toLowerCase().includes(term));
            renderDeals(filtered);
        });
    }

    // Initial render
    renderDeals(dealsData);

    // --- TRUST AGENT: Blockchain Voting & Credit ---
    const proposalsContainer = document.getElementById('dao-proposals-container');
    const scoreVal = document.querySelector('.score');

    async function fetchProposals() {
        try {
            const response = await fetch(`${window.location.origin}/dao/proposals`);
            const data = await response.json();
            renderProposals(data.proposals);
        } catch (err) {
            console.error("DAO Sync Error:", err);
            if (proposalsContainer) proposalsContainer.innerHTML = '<div class="error">Governance Node Offline</div>';
        }
    }

    function renderProposals(proposals) {
        if (!proposalsContainer) return;
        proposalsContainer.innerHTML = '';
        proposals.forEach(p => {
            const votesTotal = p.votes_for + p.votes_against;
            const percentage = votesTotal > 0 ? (p.votes_for / votesTotal) * 100 : 0;

            const card = document.createElement('div');
            card.className = 'dao-proposal glass-card';
            card.innerHTML = `
                <span class="tag">${p.status}</span>
                <h4>${p.title}</h4>
                <p>${p.description}</p>
                <div class="vote-bar">
                    <div class="fill" style="width: ${percentage}%"></div>
                </div>
                <div class="vote-stats" style="font-size: 0.8rem; margin: 0.5rem 0; color: var(--text-dim);">
                    ${p.votes_for} Support | ${p.votes_against} Against
                </div>
                <div class="vote-actions" style="display: flex; gap: 0.5rem;">
                    <button class="btn-vote" onclick="castDaoVote(${p.id}, true)" style="flex:1;">Support</button>
                    <button class="btn-vote" onclick="castDaoVote(${p.id}, false)" style="flex:1; background: rgba(239, 68, 68, 0.2); border-color: #ef4444; color: #ef4444;">Oppose</button>
                </div>
            `;
            proposalsContainer.appendChild(card);
        });
    }

    window.castDaoVote = async (proposalId, support) => {
        addActivity({
            icon: '⛓️',
            agent: 'Trust Agent',
            msg: `Broadcasting ${support ? 'Support' : 'Opposition'} to Smart Contract...`,
            time: 'Just now'
        });

        try {
            const response = await fetch(`${window.location.origin}/dao/vote?proposal_id=${proposalId}&farmer_id=farmer_123&support=${support}`, {
                method: 'POST'
            });
            const data = await response.json();

            if (data.status === "completed") {
                addActivity({
                    icon: '✅',
                    agent: 'Trust Agent',
                    msg: `Transaction Confirmed: Vote recorded on-chain.`,
                    time: 'Just now'
                });

                // Refresh Proposals & Credit Score
                fetchProposals();
                updateCreditScore();
            }
        } catch (err) {
            console.error("Voting Error:", err);
        }
    };

    async function updateCreditScore() {
        try {
            const response = await fetch(`${window.location.origin}/trust/credit-score/farmer_123`);
            const data = await response.json();
            if (scoreVal) {
                scoreVal.innerText = data.on_chain_score;
                scoreVal.style.color = '#00ffcc';
                scoreVal.style.textShadow = '0 0 15px #00ffcc';
            }
        } catch (err) { }
    }

    // Initial Fetch
    fetchProposals();

    // --- LINGUIST AGENT: Voice & Text Interaction ---
    const micBtn = document.getElementById('mic-btn');
    const lingLang = document.getElementById('ling-lang');
    const lingInput = document.getElementById('ling-input');
    const lingSendBtn = document.getElementById('ling-send-btn');

    let isRecording = false;
    let mediaRecorder;
    let audioChunks = [];

    async function processLinguist(query = null) {
        const selectedLang = lingLang.value;

        if (!query) {
            if (isRecording) return;

            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];
                isRecording = true;

                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };

                mediaRecorder.onstop = async () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                    const formData = new FormData();
                    formData.append('file', audioBlob, 'voice_note.wav');

                    addActivity({
                        icon: '📡',
                        agent: 'Linguist Agent',
                        msg: 'Analyzing audio frequency...',
                        time: 'Just now'
                    });

                    const response = await fetch(`${window.location.origin}/linguist/voice-note?lang=${selectedLang}&session_id=farmer_123`, {
                        method: 'POST',
                        body: formData
                    });
                    const data = await response.json();
                    displayLinguistResults(data.results, data.transcription);
                    isRecording = false;
                    micBtn.style.animation = 'none';
                    micBtn.innerHTML = '<i class="fa-solid fa-microphone"></i>';
                };

                mediaRecorder.start();
                micBtn.style.animation = 'pulse-mic 1.5s infinite';
                micBtn.innerHTML = '<i class="fa-solid fa-stop"></i>';

                addActivity({
                    icon: '🎙️',
                    agent: 'Linguist Agent',
                    msg: `Listening (${selectedLang})... Speak now.`,
                    time: 'Just now'
                });

                // Record for 3 seconds then stop automatically
                setTimeout(() => {
                    if (mediaRecorder.state === 'recording') {
                        mediaRecorder.stop();
                        stream.getTracks().forEach(track => track.stop());
                    }
                }, 3000);

            } catch (err) {
                console.error(err);
                addActivity({ icon: '❌', agent: 'System', msg: 'Microphone access denied.', time: 'Just now' });
            }
        } else {
            // Text mode
            addActivity({
                icon: '⌨️',
                agent: 'Linguist Agent',
                msg: `Processing ${selectedLang} text: "${query}"`,
                time: 'Just now'
            });

            try {
                const response = await fetch(`${window.location.origin}/linguist/text-query?query=${encodeURIComponent(query)}&session_id=farmer_123&lang=${selectedLang}`, {
                    method: 'POST'
                });
                const data = await response.json();
                displayLinguistResults(data.results, query);
            } catch (err) {
                addActivity({ icon: '❌', agent: 'System', msg: 'Text Hub connection error.', time: 'Just now' });
            }
        }
    }

    function displayLinguistResults(results, originalText) {
        const confidence = Math.round(results.confidence * 100);

        // Show detected language and transcription
        addActivity({
            icon: '📝',
            agent: 'Linguist Agent',
            msg: `Detected (${results.language}): "${originalText}"`,
            time: 'Just now'
        });

        // Show the localized AI response
        setTimeout(() => {
            addActivity({
                icon: '🤖',
                agent: 'Linguist Agent',
                msg: `Reply (${results.language}): "${results.response}"`,
                time: 'Just now'
            });

            // Log the intent for demonstration
            console.log(`ML Intent: ${results.intent.toUpperCase()} (${confidence}%)`);
        }, 1000);
    }

    if (micBtn) {
        micBtn.addEventListener('click', () => processLinguist());
    }

    if (lingSendBtn) {
        lingSendBtn.addEventListener('click', () => {
            const val = lingInput.value.trim();
            if (val) {
                processLinguist(val);
                lingInput.value = '';
            }
        });
        lingInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const val = lingInput.value.trim();
                if (val) {
                    processLinguist(val);
                    lingInput.value = '';
                }
            }
        });
    }

    // --- AI ASSISTANT: Chat Orchestration ---
    const chatBox = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');

    function addMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `msg ${sender}`;
        msgDiv.innerText = text;
        chatBox.appendChild(msgDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    async function handleChat() {
        const query = userInput.value.trim();
        if (!query) return;

        // Add user message to UI
        addMessage(query, 'user');
        userInput.value = '';

        try {
            const response = await fetch(`${window.location.origin}/chat/query?query=${encodeURIComponent(query)}&farmer_id=farmer_123`);
            const data = await response.json();

            // Add bot response to UI
            addMessage(data.response, 'bot');
        } catch (err) {
            addMessage("I'm having trouble connecting to my central brain. Is the backend running?", 'bot');
        }
    }

    if (sendBtn) {
        sendBtn.addEventListener('click', handleChat);
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') handleChat();
        });
    }

    // --- IMPACT AGENT: SDGs ---
    async function updateImpact() {
        try {
            const response = await fetch(`${window.location.origin}/impact/stats`);
            const data = await response.json();
            // In a real app, update DOM elements here
            console.log("SDG Impact Sync:", data.sdg_impact);
        } catch (err) { }
    }
    setInterval(updateImpact, 30000); // Sync every 30s
    updateImpact();

    // --- CHART.JS: FAOSTAT Yield Trends ---
    const yieldCtx = document.getElementById('yield-trend-chart');
    if (yieldCtx) {
        new Chart(yieldCtx, {
            type: 'line',
            data: {
                labels: ['2019', '2020', '2021', '2022', '2023', '2024'],
                datasets: [{
                    label: 'Maize Yield (tons/ha)',
                    data: [2.1, 2.3, 2.2, 2.5, 2.8, 3.1],
                    borderColor: '#00ffcc',
                    backgroundColor: 'rgba(0, 255, 204, 0.1)',
                    fill: true,
                    tension: 0.4
                }, {
                    label: 'Coffee Yield (tons/ha)',
                    data: [0.6, 0.58, 0.65, 0.7, 0.72, 0.75],
                    borderColor: '#0ea5e9',
                    backgroundColor: 'rgba(14, 165, 233, 0.1)',
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: false,
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#64748b' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#64748b' }
                    }
                },
                plugins: {
                    legend: {
                        display: true,
                        labels: { color: '#f8fafc', font: { family: 'Space Grotesk' } }
                    }
                }
            }
        });
    }
    // --- IMPACT AGENT: Yield Risk ---
    window.refreshYieldRisk = async () => {
        const container = document.getElementById('yield-risk-container');
        if (!container) return;

        container.innerHTML = '<div class="activity-item"><span>⏳</span><div><p>Analyzing FAOSTAT & GEOGLAM streams...</p></div></div>';

        try {
            const response = await fetch(`${window.location.origin}/impact/yield-risk?crop=Maize`);
            const data = await response.json();

            container.innerHTML = `
                <div class="activity-item" style="border-left-color: ${data.yield_risk.includes('High') ? '#ef4444' : '#f59e0b'};">
                    <span class="icon">🌾</span>
                    <div class="details">
                        <p><strong>${data.crop} Yield Risk (Region: ${data.region}):</strong> ${data.yield_risk}</p>
                        <span class="time">Source: ${data.source}</span>
                    </div>
                </div>
            `;
        } catch (err) {
            container.innerHTML = '<div class="activity-item"><span>❌</span><div><p>Failed to sync risk data.</p></div></div>';
        }
    };
});
