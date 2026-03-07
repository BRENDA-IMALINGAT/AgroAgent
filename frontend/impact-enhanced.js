// Enhanced Impact Tracker JavaScript
// Sustainability metrics and real carbon credit data from backend

document.addEventListener('DOMContentLoaded', () => {
    initializeImpactTracker();
});

function initializeImpactTracker() {
    // Load real data from backend
    loadImpactStats();
    loadCarbonBalance();

    // Refresh every 2 minutes
    setInterval(() => {
        loadImpactStats();
        loadCarbonBalance();
    }, 120000);
}

async function loadImpactStats() {
    try {
        const res = await fetch('/impact/stats');
        const data = await res.json();
        if (data.status === 'success') {
            const stats = data.data;
            // Update carbon element
            const carbonEl = document.getElementById('carbon-earned');
            if (carbonEl) carbonEl.textContent = `${stats.total_carbon_credits || 0} tCO2e`;

            // Update farmer count if element exists
            const farmerEl = document.getElementById('farmers-registered');
            if (farmerEl) farmerEl.textContent = stats.registered_farmers || 0;

            // Update total trades
            const tradeEl = document.getElementById('total-trades');
            if (tradeEl) tradeEl.textContent = stats.total_trades || 0;

            // Update average trust
            const trustEl = document.getElementById('avg-trust');
            if (trustEl) trustEl.textContent = stats.average_trust_score ? stats.average_trust_score.toFixed(1) : '--';
        }
    } catch (err) {
        console.error('Impact stats fetch error:', err);
    }
}

async function loadCarbonBalance() {
    try {
        const res = await fetch('/carbon/balance/farmer_001');
        const data = await res.json();
        const carbonEl = document.getElementById('carbon-earned');
        if (carbonEl && data.balance !== undefined) {
            carbonEl.textContent = `${data.balance} tCO2e`;
        }
        // Show projects if any
        if (data.projects && data.projects.length > 0) {
            const container = document.getElementById('carbon-projects-list');
            if (container) {
                container.innerHTML = data.projects.map(p => `
                    <div style="padding: 0.6rem; background: rgba(16,185,129,0.06); border-radius: 8px; margin-bottom: 0.4rem; border: 1px solid rgba(16,185,129,0.15);">
                        <div style="font-weight: 600; font-size: 0.85rem;">${p.methodology} Project</div>
                        <div style="font-size: 0.75rem; color: var(--text-dim);">${p.hectares} ha &middot; Est. ${p.estimated_credits} tCO2/yr &middot; ${p.status}</div>
                    </div>
                `).join('');
            }
        }
    } catch (err) {
        console.error('Carbon balance fetch error:', err);
    }
}

async function updateSustainabilityMetrics() {
    const button = event?.target;
    if (button) {
        button.style.opacity = '0.6';
        button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Updating...';
    }

    try {
        await loadImpactStats();
        await loadCarbonBalance();
        updateSDGProgress();

        setTimeout(() => {
            if (button) {
                button.style.opacity = '1';
                button.innerHTML = 'Update Metrics';
            }
        }, 1000);
    } catch (error) {
        console.error('Sustainability update error:', error);
        if (button) {
            button.style.opacity = '1';
            button.innerHTML = 'Update Failed';
        }
    }
}

function updateSDGProgress() {
    // No-op: hardcoded SDG percentages removed
}