// Handle response with Ghanaian phrases
function handleResponse(response) {
    const url = UNIQUE_ID ? `/handle-response/${UNIQUE_ID}/` : '/handle-response/';
    const timeSpent = Math.floor((Date.now() - window.startTime) / 1000);
    
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ response: response, time_spent: timeSpent })
    })
    .then(res => res.json())
    .then(data => {
        showModal(data.message);
        // After fetch success, show a "Sent!" toast
const toast = document.createElement('div');
toast.textContent = '✅ Sent!';
toast.style.cssText = `
    position: fixed;
    top: 20px;
    left: 50%;
    transform: translateX(-50%);
    background: #006B3F;
    color: white;
    padding: 10px 30px;
    border-radius: 50px;
    font-weight: bold;
    z-index: 10000;
    animation: fadeOut 2s forwards;
`;
document.body.appendChild(toast);
setTimeout(() => toast.remove(), 2000);

// Add keyframe animation if not present
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        0% { opacity: 1; }
        70% { opacity: 1; }
        100% { opacity: 0; }
    }
`;
document.head.appendChild(style);
        if (response === 'yes') {
            createConfetti();
            createGhanaStars();
            setTimeout(() => {
                window.location.href = '/success/';
            }, 3000);
        } else {
            // Funny animation for "No"
            const noBtn = document.querySelector('.btn-no');
            noBtn.style.transform = 'translateX(' + (Math.random() * 100 - 50) + 'px)';
            noBtn.style.backgroundColor = '#FCD116';
            noBtn.style.color = '#CE1126';
            
            // Play sad drum sound (simulated)
            console.log("🥁 Agoo... Think again!");
            
            setTimeout(() => {
                noBtn.style.transform = 'translateX(0)';
                noBtn.style.backgroundColor = '#CE1126';
                noBtn.style.color = '#FCD116';
            }, 500);
        }
    });
}

// Play victory drum (simulated)
function playVictoryDrum() {
    const drums = ['🥁', '🎵', '🎶'];
    let count = 0;
    const interval = setInterval(() => {
        if (count < 5) {
            console.log(drums[count % drums.length]);
            count++;
        } else {
            clearInterval(interval);
        }
    }, 300);
}

// Create Ghana stars
function createGhanaStars() {
    for (let i = 0; i < 30; i++) {
        setTimeout(() => {
            const star = document.createElement('div');
            star.innerHTML = '⭐';
            star.style.position = 'fixed';
            star.style.left = Math.random() * 100 + '%';
            star.style.top = '-50px';
            star.style.fontSize = (Math.random() * 30 + 20) + 'px';
            star.style.color = '#FCD116';
            star.style.zIndex = '1000';
            star.style.animation = `fallStar ${Math.random() * 3 + 2}s linear`;
            star.style.pointerEvents = 'none';
            
            document.body.appendChild(star);
            
            setTimeout(() => {
                star.remove();
            }, 5000);
        }, i * 100);
    }
}

// CSS for falling stars
const style = document.createElement('style');
style.textContent = `
    @keyframes fallStar {
        0% {
            transform: translateY(0) rotate(0deg);
            opacity: 1;
        }
        100% {
            transform: translateY(100vh) rotate(360deg);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Create confetti in Ghana colors
function createConfetti() {
    const colors = ['#CE1126', '#FCD116', '#006B3F', '#000000'];
    for (let i = 0; i < 150; i++) {
        const confetti = document.createElement('div');
        confetti.className = 'confetti-piece';
        confetti.style.position = 'fixed';
        confetti.style.left = Math.random() * 100 + '%';
        confetti.style.top = '-20px';
        confetti.style.width = Math.random() * 10 + 5 + 'px';
        confetti.style.height = Math.random() * 10 + 5 + 'px';
        confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
        confetti.style.borderRadius = Math.random() > 0.5 ? '50%' : '0';
        confetti.style.animation = `confettiFall ${Math.random() * 3 + 2}s linear`;
        confetti.style.zIndex = '9999';
        confetti.style.pointerEvents = 'none';
        
        if (Math.random() > 0.7) {
            confetti.innerHTML = '⭐';
            confetti.style.backgroundColor = 'transparent';
            confetti.style.fontSize = '20px';
        }
        
        document.body.appendChild(confetti);
        
        setTimeout(() => {
            confetti.remove();
        }, 5000);
    }
}

// Add confetti animation
const confettiStyle = document.createElement('style');
confettiStyle.textContent = `
    @keyframes confettiFall {
        0% {
            transform: translateY(0) rotate(0deg);
            opacity: 1;
        }
        100% {
            transform: translateY(100vh) rotate(720deg);
            opacity: 0;
        }
    }
`;
document.head.appendChild(confettiStyle);

// GSAP Animations with Ghana theme
gsap.from('.proposal-message p', {
    opacity: 0,
    y: 50,
    duration: 1,
    stagger: 0.5,
    delay: 1
});

gsap.to('.heart', {
    scale: 1.2,
    duration: 0.5,
    repeat: -1,
    yoyo: true,
    ease: 'power1.inOut'
});

gsap.to('.black-star', {
    rotation: 360,
    duration: 10,
    repeat: -1,
    ease: 'none'
});

// Helper function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Close modal
function closeModal() {
    document.getElementById('responseModal').style.display = 'none';
}

// Create Ghana balloons
function createGhanaBalloons() {
    const colors = ['#CE1126', '#FCD116', '#006B3F'];
    for (let i = 0; i < 15; i++) {
        setTimeout(() => {
            const balloon = document.createElement('div');
            balloon.className = 'balloon';
            balloon.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
            balloon.style.left = Math.random() * 100 + '%';
            balloon.style.animationDuration = (Math.random() * 3 + 4) + 's';
            document.querySelector('.floating-elements').appendChild(balloon);
            
            // Add star to some balloons
            if (Math.random() > 0.5) {
                const star = document.createElement('span');
                star.innerHTML = '⭐';
                star.style.position = 'absolute';
                star.style.top = '-15px';
                star.style.left = '50%';
                star.style.transform = 'translateX(-50%)';
                star.style.fontSize = '12px';
                balloon.appendChild(star);
            }
            
            setTimeout(() => {
                balloon.remove();
            }, 7000);
        }, i * 800);
    }
}

// Play Ghana National Anthem snippet (simulated)
function playAnthemSnippet() {
    const lyrics = [
        "God bless our homeland Ghana",
        "And make our nation great and strong",
        "Bold to defend forever",
        "The cause of Freedom and of Right"
    ];
    
    let index = 0;
    const interval = setInterval(() => {
        if (index < lyrics.length) {
            console.log("🎵 " + lyrics[index]);
            index++;
        } else {
            clearInterval(interval);
        }
    }, 2000);
}

// Initialize animations
window.addEventListener('load', () => {
    createGhanaBalloons();
    // Uncomment next line if you want anthem snippet (console only)
    // playAnthemSnippet();
    
    // Add Ghana Independence Day greeting in Twi
    console.log("🇬🇭 Afehyia Pa! (Happy Independence Day!) 🇬🇭");
});

// Add touch of Ghanaian proverbs
const proverbs = [
    "Obi nkyerɛ obuo mu ba. (One does not teach the child of the snail to crawl.)",
    "Sɛ wo yɛ onipa pa a, wɔnka wo ho asɛm. (If you are a good person, they don't talk about you.)",
    "Nnipa nyinaa yɛ Onyame mma. (All people are God's children.)"
];

// Randomly show a proverb
setTimeout(() => {
    const randomProverb = proverbs[Math.floor(Math.random() * proverbs.length)];
    console.log("💭 Ghanaian Wisdom: " + randomProverb);
}, 5000);

// Send message to crush
function sendMessage() {
    const message = document.getElementById('crushMessage').value.trim();
    if (!message) {
        alert('Please type a message first!');
        return;
    }
    
    // Get unique_id from the global variable (set in template)
    const url = `/send-message/${UNIQUE_ID}/`;
    
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ message: message })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            // Show "Sent!" toast
            showToast('✅ Message sent!');
            document.getElementById('crushMessage').value = ''; // optional clear
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Network error. Please try again.');
    });
}

// Toast helper (reuse from earlier or add this)
function showToast(text) {
    const toast = document.createElement('div');
    toast.textContent = text;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        background: #006B3F;
        color: white;
        padding: 10px 30px;
        border-radius: 50px;
        font-weight: bold;
        z-index: 10000;
        animation: fadeOut 2s forwards;
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 2000);
}

// Ensure fadeOut animation exists
if (!document.querySelector('#toastStyles')) {
    const style = document.createElement('style');
    style.id = 'toastStyles';
    style.textContent = `
        @keyframes fadeOut {
            0% { opacity: 1; }
            70% { opacity: 1; }
            100% { opacity: 0; }
        }
    `;
    document.head.appendChild(style);
}