document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyze-btn');
    const urlInput = document.getElementById('video-url');
    const resultsContainer = document.getElementById('results-container');
    const errorMessage = document.getElementById('error-message');
    const loader = document.querySelector('.loader');
    const btnText = document.querySelector('.btn-text');
    const videoPlayer = document.getElementById('video-player');
    const timeline = document.getElementById('timeline');

    // Stats counters
    const countVerified = document.getElementById('count-verified');
    const countHallucination = document.getElementById('count-hallucination');
    const countUnverifiable = document.getElementById('count-unverifiable');

    analyzeBtn.addEventListener('click', async () => {
        const url = urlInput.value.trim();
        if (!url) return;

        // Reset UI
        errorMessage.classList.add('hidden');
        resultsContainer.classList.add('hidden');
        setLoading(true);

        try {
            // Extract video ID for embed
            const videoId = extractVideoId(url);
            if (videoId) {
                videoPlayer.src = `https://www.youtube.com/embed/${videoId}`;
            }

            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Analysis failed');
            }

            const data = await response.json();
            renderResults(data.results);
            resultsContainer.classList.remove('hidden');

        } catch (error) {
            errorMessage.textContent = error.message;
            errorMessage.classList.remove('hidden');
        } finally {
            setLoading(false);
        }
    });

    function setLoading(isLoading) {
        analyzeBtn.disabled = isLoading;
        if (isLoading) {
            loader.classList.remove('hidden');
            btnText.classList.add('hidden');
        } else {
            loader.classList.add('hidden');
            btnText.classList.remove('hidden');
        }
    }

    function extractVideoId(url) {
        const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|\&v=)([^#\&\?]*).*/;
        const match = url.match(regExp);
        return (match && match[2].length === 11) ? match[2] : null;
    }

    function renderResults(results) {
        timeline.innerHTML = '';
        let v = 0, h = 0, u = 0;

        results.forEach(item => {
            // Update stats
            if (item.status === 'VERIFIED') v++;
            else if (item.status === 'HALLUCINATION') h++;
            else u++;

            // Create Card
            const card = document.createElement('div');
            card.className = `claim-card ${item.status.toLowerCase()}`;
            
            const correctionHtml = item.status === 'HALLUCINATION' && item.correction 
                ? `<div style="margin-top: 10px; color: var(--verified-color);"><strong>Correction:</strong> ${item.correction}</div>` 
                : '';

            const sourceHtml = item.source 
                ? `<a href="${item.source}" target="_blank" class="source-link">🔗 Source</a>` 
                : '';

            card.innerHTML = `
                <div class="card-header">
                    <span class="timestamp" onclick="seekVideo(${item.timestamp})">⏱ ${formatTime(item.timestamp)}</span>
                    <span class="status-badge">${item.status}</span>
                </div>
                <div class="claim-text">"${item.claim}"</div>
                <div class="evidence-box">
                    <strong>Analysis:</strong>
                    ${item.reasoning}
                    ${correctionHtml}
                    ${sourceHtml}
                </div>
            `;
            timeline.appendChild(card);
        });

        // Animate counters
        animateValue(countVerified, 0, v, 1000);
        animateValue(countHallucination, 0, h, 1000);
        animateValue(countUnverifiable, 0, u, 1000);
    }

    function formatTime(seconds) {
        const date = new Date(seconds * 1000);
        const mm = date.getUTCMinutes();
        const ss = date.getUTCSeconds().toString().padStart(2, '0');
        return `${mm}:${ss}`;
    }

    // Helper for counter animation
    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }
});

// Global function for seeking
window.seekVideo = function(seconds) {
    const iframe = document.getElementById('video-player');
    // Need to reload src with start param or use YouTube Player API (simpler here to just reload)
    // Actually, standard iframe doesn't support seek easily without API.
    // Let's try adding ?start=seconds to the src
    let src = iframe.src;
    src = src.split('?')[0]; // Remove existing params
    iframe.src = `${src}?start=${Math.floor(seconds)}&autoplay=1`;
};
