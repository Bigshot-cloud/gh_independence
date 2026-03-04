class ProposalTracker {
    constructor(uniqueId) {
        this.uniqueId = uniqueId;
        this.startTime = Date.now();
        this.setupTracking();
    }
    setupTracking() {
        // Track button hovers
        document.querySelectorAll('.btn-yes, .btn-no').forEach(btn => {
            btn.addEventListener('mouseenter', (e) => {
                const button = e.target.classList.contains('btn-yes') ? 'yes' : 'no';
                fetch(`/track-interaction/${this.uniqueId}/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ hovered: button })
                });
            });
        });
        // Track time on beforeunload
        window.addEventListener('beforeunload', () => {
            const timeSpent = Math.floor((Date.now() - this.startTime) / 1000);
            navigator.sendBeacon(`/track-interaction/${this.uniqueId}/`, JSON.stringify({
                time_spent: timeSpent
            }));
        });
    }
}

if (UNIQUE_ID) {
    new ProposalTracker(UNIQUE_ID);
}