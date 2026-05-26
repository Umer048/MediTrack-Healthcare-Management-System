// ========== GLOBAL JS FOR HMS ==========
// Theme Toggle
function toggleTheme() {
    const html = document.documentElement;
    const current = html.getAttribute('data-theme');
    const newTheme = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('hms_theme', newTheme);
    updateThemeUI(newTheme);
}

function updateThemeUI(theme) {
    const icon = document.getElementById('themeIcon');
    const label = document.getElementById('themeLabel');
    if (theme === 'dark') {
        icon.className = 'bi bi-sun-fill';
        label.innerText = 'Light Mode';
    } else {
        icon.className = 'bi bi-moon-fill';
        label.innerText = 'Dark Mode';
    }
}

// load saved theme
const savedTheme = localStorage.getItem('hms_theme');
if (savedTheme) {
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeUI(savedTheme);
}

// Sidebar toggle (mobile)
function toggleSidebar() {
    const sidebar = document.getElementById('hmsSidebar');
    sidebar.classList.toggle('open');
}

// Global search (patients)
const searchInput = document.getElementById('globalSearch');
const resultsDiv = document.getElementById('searchResults');
if (searchInput) {
    searchInput.addEventListener('input', function() {
        const q = this.value.trim();
        if (q.length < 2) {
            resultsDiv.style.display = 'none';
            return;
        }
        fetch(`/search?q=${encodeURIComponent(q)}`)
            .then(res => res.json())
            .then(data => {
                if (data.length) {
                    resultsDiv.innerHTML = data.map(p => `
                        <div class="search-result-item" onclick="location.href='#'">
                            <strong>${p.full_name}</strong> (${p.age} yrs, ${p.blood_group || 'N/A'})
                        </div>
                    `).join('');
                    resultsDiv.style.display = 'block';
                } else {
                    resultsDiv.innerHTML = '<div class="search-result-item">No patients found</div>';
                    resultsDiv.style.display = 'block';
                }
            });
    });
    // hide on click outside
    document.addEventListener('click', function(e) {
        if (!searchInput.contains(e.target) && !resultsDiv.contains(e.target))
            resultsDiv.style.display = 'none';
    });
}

// Fetch unread notification count
function updateNotifBadge() {
    fetch('/api/unread_count')
        .then(res => res.json())
        .then(data => {
            const badge = document.getElementById('notifBadge');
            const dot = document.getElementById('notifDot');
            if (data.count > 0) {
                badge.innerText = data.count;
                badge.style.display = 'inline-block';
                dot.style.display = 'block';
            } else {
                badge.style.display = 'none';
                dot.style.display = 'none';
            }
        });
}
setInterval(updateNotifBadge, 30000);
updateNotifBadge();

// Confirm delete actions
document.querySelectorAll('.delete-confirm').forEach(btn => {
    btn.addEventListener('click', (e) => {
        if (!confirm('Are you sure?')) e.preventDefault();
    });
});