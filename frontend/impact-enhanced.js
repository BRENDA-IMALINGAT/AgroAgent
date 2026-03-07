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
    // Stats elements removed from current layout - no-op
}

async function loadCarbonBalance() {
    // Carbon balance elements removed from current layout - no-op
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