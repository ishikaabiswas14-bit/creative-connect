const API_URL = '';
const BOOKING_API_URL = '';
const AUTH_API_URL = '';

function initTheme() {
    const saved = localStorage.getItem('theme');
    if (saved === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
}

function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    
    const icon = document.querySelector('.theme-toggle i');
    if (icon) {
        icon.className = next === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }
}

initTheme();


function showToast(message, type = 'info', duration = 3000) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-times-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    
    toast.innerHTML = `
        <i class="fas ${icons[type]}" style="color: var(--${type === 'info' ? 'primary' : type})"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}


function animateCounters() {
    const counters = document.querySelectorAll('[data-count]');
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-count'));
        const duration = 2000;
        const step = target / (duration / 16);
        let current = 0;
        
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            counter.textContent = Math.floor(current).toLocaleString('en-IN');
        }, 16);
    });
}


function showSkeletonLoader(count = 6) {
    const container = document.getElementById('results-container');
    container.innerHTML = '';
    
    for (let i = 0; i < count; i++) {
        const skeleton = document.createElement('div');
        skeleton.className = 'skeleton-card';
        skeleton.innerHTML = `
            <div class="skeleton-line" style="width: 60%; height: 20px;"></div>
            <div class="skeleton-line" style="width: 40%; height: 14px;"></div>
            <div class="skeleton-line" style="width: 80%;"></div>
            <div class="skeleton-line" style="width: 70%;"></div>
            <div class="skeleton-line" style="width: 50%;"></div>
            <div class="skeleton-line" style="width: 100%; height: 40px; margin-top: 20px;"></div>
        `;
        container.appendChild(skeleton);
    }
}

async function searchArtists() {
    const category = document.getElementById('category').value;
    const city = document.getElementById('city').value;
    const budget = document.getElementById('budget').value;
    const experienceFilter = document.getElementById('experienceFilter')?.value || 'all';
    const sortBy = document.getElementById('sortBy')?.value || 'match';

    // ✅ FIX: SAFELY GET USER EMAIL
    const userStr = localStorage.getItem('user');
    const venueEmail = userStr ? JSON.parse(userStr).email : '';

    const container = document.getElementById('results-container');
    const title = document.getElementById('resultsTitle');
    const meta = document.getElementById('resultsMeta');

    title.textContent = `Finding ${category}s in ${city}...`;
    meta.textContent = '';
    showSkeletonLoader();

    try {
        const response = await fetch(`${API_URL}/recommend`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                category: category,
                city: city,
                budget: parseInt(budget),
                venue_email: venueEmail, // <--- Now this variable exists!
                top_n: 6
            })
        });

        const data = await response.json();

        if (data.status === 'success' && data.recommendations.length > 0) {
            let results = data.recommendations;

            // Apply experience filter
            if (experienceFilter !== 'all') {
                if (experienceFilter === '0-3') {
                    results = results.filter(a => a.experience <= 3);
                } else if (experienceFilter === '3-7') {
                    results = results.filter(a => a.experience > 3 && a.experience <= 7);
                } else if (experienceFilter === '7+') {
                    results = results.filter(a => a.experience > 7);
                }
            }

            // Apply sorting
            if (sortBy === 'rating') {
                results.sort((a, b) => (b.rating === 'No ratings yet' ? 0 : b.rating) - (a.rating === 'No ratings yet' ? 0 : a.rating));
            } else if (sortBy === 'price_low') {
                results.sort((a, b) => a.price_min - b.price_min);
            } else if (sortBy === 'price_high') {
                results.sort((a, b) => b.price_max - a.price_max);
            }

            results = results.slice(0, 6);

            title.innerHTML = `Top ${results.length} <span class="gradient-text">${category}s</span> in ${city}`;
            meta.textContent = `Budget: ₹${budget} • ${experienceFilter === 'all' ? 'All experience' : experienceFilter + ' years'}`;
            setTimeout(() => displayResults(results), 400);
        } else {
            title.textContent = `No results found`;
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">🔍</div>
                    <h3>No artists found</h3>
                    <p>Try increasing your budget or changing the city</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error:', error);
        title.textContent = 'Connection Error';
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">⚠️</div>
                <h3>Cannot reach AI service</h3>
                <p>Make sure api_mysql.py is running on port 5001</p>
            </div>
        `;
        showToast('Error connecting to AI service', 'error');
    }
}


function displayResults(artists) {
    const container = document.getElementById('results-container');
    container.innerHTML = '';

    artists.forEach((artist, index) => {
        const card = document.createElement('div');
        card.className = 'artist-card';
        card.style.animationDelay = `${index * 0.08}s`;

        const badge = artist.is_new
            ? '<span class="badge badge-new">🆕 New Artist</span>'
            : '<span class="badge badge-established">⭐ Established</span>';

        const rating = artist.is_new ? '✨ No ratings yet' : `⭐ ${artist.rating}`;

        card.innerHTML = `
            <div class="name">${artist.name}</div>
            <div class="category">${artist.category} • ${artist.tier || 'Artist'}</div>
            <div class="details">📍 ${artist.city}</div>
            <div class="details">${rating} • 🎯 ${artist.total_bookings} bookings</div>
            <div class="details">💰 ₹${artist.price_min.toLocaleString('en-IN')} - ₹${artist.price_max.toLocaleString('en-IN')}</div>
            <div class="details">📅 ${artist.experience} years experience</div>
            <div style="margin-top: 16px; display: flex; gap: 10px; flex-wrap: wrap;">
                <span class="match-score">🎯 ${artist.match_score}% Match</span>
                ${badge}
            </div>
            
            <!-- NEW: Flex container for the two buttons -->
            <div style="display: flex; gap: 10px; margin-top: 15px;">
                <button class="book-btn" style="flex: 2; margin-top: 0;" onclick="bookArtist('${artist.artist_id}', '${artist.name}', ${artist.price_min})">
                    <i class="fas fa-calendar-check"></i>
                    Book ${artist.name.split(' ')[0]}
                </button>
                <button class="btn btn-ghost" style="flex: 1; border: 1px solid var(--border); border-radius: var(--radius-md); font-size: 1.2rem; cursor: pointer; background: var(--bg-tertiary);" onclick="toggleFavorite('${artist.artist_id}')">
                    ❤️
                </button>
            </div>
        `;

        container.appendChild(card);
    });
}


// BOOK ARTIST

async function bookArtist(artistId, artistName, price) {
    const user = JSON.parse(localStorage.getItem('user'));

    if (!user) {
        showToast('Please login first!', 'warning');
        setTimeout(() => window.location.href = 'login.html', 800);
        return;
    }

    const eventDate = prompt('📅 Enter event date (YYYY-MM-DD):', '2026-12-25');
    if (!eventDate) return;

    const eventType = prompt('🎉 Enter event type (Wedding/Corporate/Party):', 'Wedding');
    if (!eventType) return;

    showToast('Sending booking request...', 'info');

    try {
        const response = await fetch(`${BOOKING_API_URL}/book`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                artist_id: artistId,
                venue_name: user.email,
                event_date: eventDate,
                event_type: eventType,
                amount: price
            })
        });

        const data = await response.json();
        if (data.status === 'success') {
            showToast(`✅ Booking sent to ${artistName}!`, 'success');
        } else {
            showToast('Booking failed: ' + data.message, 'error');
        }
    } catch (error) {
        console.error('Booking error:', error);
        showToast('Error connecting to booking service', 'error');
    }
}


async function toggleFavorite(artistId) {
    const user = JSON.parse(localStorage.getItem('user'));
    if (!user) {
        showToast('Please login first!', 'warning');
        return;
    }

    try {
        const res = await fetch('/favorite/toggle', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_email: user.email, artist_id: artistId })
        });
        const data = await res.json();
        if(data.status === 'success') {
            showToast(data.message, 'success');
        }
    } catch (e) {
        showToast('Error updating favorites', 'error');
    }
}


window.addEventListener('DOMContentLoaded', () => {
    // ... your existing DOMContentLoaded code ...
});

window.addEventListener('DOMContentLoaded', () => {
    animateCounters();
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const icon = document.querySelector('.theme-toggle i');
    if (icon) {
        icon.className = currentTheme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }
});