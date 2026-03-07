// Enhanced Sentinel Vision JavaScript
// Real image analysis with drag-and-drop upload

document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('image-drop-zone');
    const fileInput = document.getElementById('image-upload');
    const progressDiv = document.getElementById('analysis-progress');
    const resultDiv = document.getElementById('vision-result');

    // Drag and drop functionality
    if (dropZone) {
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });

        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('dragover');
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleImageUpload(files[0]);
            }
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleImageUpload(e.target.files[0]);
            }
        });
    }

    async function handleImageUpload(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file (JPG, PNG, WebP)');
            return;
        }

        // Show progress
        progressDiv.style.display = 'block';
        resultDiv.style.display = 'none';
        
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress >= 90) {
                clearInterval(progressInterval);
                progress = 90;
            }
            document.getElementById('progress-fill').style.width = `${progress}%`;
            document.getElementById('progress-percent').textContent = `${Math.round(progress)}%`;
        }, 200);

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('/sentinel/detect', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            
            clearInterval(progressInterval);
            document.getElementById('progress-fill').style.width = '100%';
            document.getElementById('progress-percent').textContent = '100%';

            setTimeout(() => {
                progressDiv.style.display = 'none';
                resultDiv.style.display = 'block';
                
                const analysis = result.analysis || {};
                const confidence = analysis.confidence || 0;
                const confPct = (confidence * 100).toFixed(1);
                document.getElementById('confidence-score').textContent = `Confidence: ${confPct}%`;

                // Severity color
                const sevColors = { None: '#28a745', Low: '#ffc107', Moderate: '#fd7e14', High: '#dc3545', Critical: '#6f1d1b' };
                const sevColor = sevColors[analysis.severity] || '#6c757d';

                // Build recommendations list
                const recs = analysis.recommendations || [];
                const recsHtml = recs.length > 0
                    ? '<ul style="margin:0.3rem 0 0 1rem;padding:0;">' + recs.map(r => `<li style="margin-bottom:0.3rem;">${r}</li>`).join('') + '</ul>'
                    : '';

                // Build color-analysis breakdown if available
                let colorHtml = '';
                const ca = analysis.image_analysis;
                if (ca) {
                    const bars = [
                        { label: 'Healthy (green)', pct: ca.green_healthy_pct, color: '#28a745' },
                        { label: 'Diseased (brown)', pct: ca.brown_diseased_pct, color: '#8B4513' },
                        { label: 'Chlorosis (yellow)', pct: ca.yellow_chlorosis_pct, color: '#ffc107' },
                        { label: 'Rust (orange)', pct: ca.orange_rust_pct, color: '#fd7e14' },
                        { label: 'Necrotic (dark)', pct: ca.dark_necrotic_pct, color: '#343a40' },
                        { label: 'Mold (white)', pct: ca.white_mold_pct, color: '#adb5bd' },
                    ];
                    const barItems = bars.map(b => `
                        <div style="display:flex;align-items:center;gap:0.4rem;margin-bottom:0.25rem;font-size:0.85rem;">
                            <span style="width:120px;">${b.label}</span>
                            <div style="flex:1;background:#e9ecef;border-radius:4px;height:14px;overflow:hidden;">
                                <div style="width:${Math.min(b.pct, 100)}%;height:100%;background:${b.color};border-radius:4px;transition:width 0.5s;"></div>
                            </div>
                            <span style="width:45px;text-align:right;">${b.pct}%</span>
                        </div>
                    `).join('');
                    const spotsInfo = ca.lesion_spots_found != null ? `<div style="font-size:0.85rem;margin-top:0.3rem;">Lesion spots detected: <strong>${ca.lesion_spots_found}</strong></div>` : '';
                    colorHtml = `
                        <div style="margin-top:1rem;padding:0.8rem;background:rgba(0,0,0,0.03);border-radius:8px;">
                            <strong style="color:var(--primary);font-size:0.9rem;">Image Analysis Breakdown</strong>
                            <div style="margin-top:0.5rem;">${barItems}</div>
                            ${spotsInfo}
                        </div>
                    `;
                }

                // Source badge
                const source = analysis.source || 'AI Analysis';
                const sourceBadge = `<div style="margin-top:0.6rem;"><span style="background:var(--primary);color:#fff;padding:2px 8px;border-radius:10px;font-size:0.75rem;">${source}</span></div>`;

                document.getElementById('vision-content').innerHTML = `
                    <div style="margin-bottom:0.8rem;">
                        <strong style="color:var(--primary);">Detection:</strong> ${analysis.disease_detected || 'Unknown'}
                    </div>
                    <div style="margin-bottom:0.8rem;">
                        <strong style="color:var(--primary);">Severity:</strong>
                        <span style="color:${sevColor};font-weight:600;">${analysis.severity || 'Unknown'}</span>
                    </div>
                    <div style="margin-bottom:0.8rem;">
                        <strong style="color:var(--primary);">Affected Area:</strong> ${analysis.affected_area_percent != null ? analysis.affected_area_percent + '%' : 'N/A'}
                    </div>
                    <div style="margin-bottom:0.8rem;">
                        <strong style="color:var(--primary);">Recommendation:</strong><br>
                        ${analysis.recommendation || 'Continue regular monitoring.'}
                        ${recsHtml}
                    </div>
                    ${colorHtml}
                    ${sourceBadge}
                `;
            }, 800);

        } catch (error) {
            console.error('Analysis error:', error);
            clearInterval(progressInterval);
            progressDiv.style.display = 'none';
            alert('Analysis failed. Please try again.');
        }
    }

    console.log('Sentinel Vision Enhanced UI Loaded - Real Image Analysis Active');
});