// ========================================
// API Configuration
// ========================================
const API_BASE = '/api';

// ========================================
// Utility Functions
// ========================================
function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            ${type === 'success' 
                ? '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>'
                : '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>'
            }
        </svg>
        <span>${message}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function showLoading() {
    const overlay = document.querySelector('.loading-overlay');
    if (overlay) overlay.classList.add('active');
}

function hideLoading() {
    const overlay = document.querySelector('.loading-overlay');
    if (overlay) overlay.classList.remove('active');
}

function getToken() {
    return localStorage.getItem('token');
}

function getUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

function setAuthData(token, user) {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
}

function clearAuthData() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    return date.toLocaleDateString('id-ID', options);
}

function formatShortDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('id-ID', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    });
}

// ========================================
// Auth Functions
// ========================================
async function register(event) {
    event.preventDefault();

    const npm = document.getElementById('npm').value.trim();
    const nama = document.getElementById('nama').value.trim();
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword')?.value;

    if (!npm || !nama || !password) {
        showToast('Semua field harus diisi', 'error');
        return;
    }

    if (confirmPassword && password !== confirmPassword) {
        showToast('Password tidak cocok', 'error');
        return;
    }

    showLoading();

    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ npm, nama, password })
        });

        const data = await response.json();

        if (data.success) {
            showToast(data.message, 'success');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1500);
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast('Terjadi kesalahan pada server', 'error');
    } finally {
        hideLoading();
    }
}

async function login(event) {
    event.preventDefault();

    const npm = document.getElementById('npm').value.trim();
    const password = document.getElementById('password').value;

    if (!npm || !password) {
        showToast('NPM dan password harus diisi', 'error');
        return;
    }

    showLoading();

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ npm, password })
        });

        const data = await response.json();

        if (data.success) {
            setAuthData(data.token, data.user);
            showToast(data.message, 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 1000);
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast('Terjadi kesalahan pada server', 'error');
    } finally {
        hideLoading();
    }
}

function logout() {
    clearAuthData();
    window.location.href = '/login';
}

// ========================================
// Dashboard Functions
// ========================================
async function loadDashboard() {
    const token = getToken();
    const user = getUser();

    if (!token || !user) {
        window.location.href = '/login';
        return;
    }

    // Display user info
    const userNameEl = document.querySelector('.user-name');
    const userNpmEl = document.querySelector('.user-npm');
    const userAvatarEl = document.querySelector('.user-avatar');
    const dashboardNamaEl = document.getElementById('dashboardNama');

    if (userNameEl) userNameEl.textContent = user.nama;
    if (userNpmEl) userNpmEl.textContent = `NPM: ${user.npm}`;
    if (userAvatarEl) userAvatarEl.textContent = user.nama.charAt(0).toUpperCase();
    if (dashboardNamaEl) dashboardNamaEl.textContent = user.nama;

    // Load subjects and today's attendance
    await Promise.all([
        loadSubjects(),
        loadTodayAttendance(),
        loadHistory()
    ]);
}

async function loadSubjects() {
    try {
        const response = await fetch(`${API_BASE}/attendance/subjects`);
        const data = await response.json();

        if (data.success) {
            renderSubjects(data.subjects);
        }
    } catch (error) {
        showToast('Gagal memuat mata kuliah', 'error');
    }
}

async function loadTodayAttendance() {
    const token = getToken();

    try {
        const response = await fetch(`${API_BASE}/attendance/today`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        const data = await response.json();

        if (data.success) {
            markCompletedSubjects(data.todayAttendance);
        }
    } catch (error) {
        console.error('Failed to load today attendance:', error);
    }
}

function renderSubjects(subjects) {
    const container = document.getElementById('subjectsContainer');
    if (!container) return;

    container.innerHTML = subjects.map((subject, index) => `
        <div class="subject-card animate-in delay-${(index % 4) + 1}" data-subject="${subject}">
            <div class="subject-header">
                <span class="subject-name">${subject}</span>
                <span class="subject-badge badge-pending" id="badge-${subject.replace(/\s+/g, '-')}">Belum Absen</span>
            </div>
            <a href="/attendance/${encodeURIComponent(subject)}" class="btn btn-primary btn-full">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9 11l3 3L22 4"></path>
                    <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
                </svg>
                Isi Absensi
            </a>
        </div>
    `).join('');
}

function markCompletedSubjects(attendances) {
    attendances.forEach(att => {
        const badgeId = `badge-${att.mataKuliah.replace(/\s+/g, '-')}`;
        const badge = document.getElementById(badgeId);
        const card = document.querySelector(`[data-subject="${att.mataKuliah}"]`);

        if (badge) {
            badge.textContent = att.status;
            badge.className = 'subject-badge badge-success';
        }

        if (card) {
            card.classList.add('completed');
        }
    });
}

async function loadHistory() {
    const token = getToken();

    try {
        const response = await fetch(`${API_BASE}/attendance/history`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        const data = await response.json();

        if (data.success) {
            renderHistory(data.history);
        }
    } catch (error) {
        showToast('Gagal memuat riwayat', 'error');
    }
}

function renderHistory(history) {
    const container = document.getElementById('historyContainer');
    const tableBody = document.getElementById('historyTableBody');

    if (!container || !tableBody) return;

    if (history.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="16" y1="2" x2="16" y2="6"></line>
                    <line x1="8" y1="2" x2="8" y2="6"></line>
                    <line x1="3" y1="10" x2="21" y2="10"></line>
                </svg>
                <p>Belum ada riwayat absensi</p>
            </div>
        `;
        return;
    }

    tableBody.innerHTML = history.map(item => `
        <tr>
            <td>${item.mataKuliah}</td>
            <td>${formatShortDate(item.tanggal)}</td>
            <td>
                <span class="status-badge status-${item.status.toLowerCase()}">${item.status}</span>
            </td>
        </tr>
    `).join('');
}

// ========================================
// Attendance Page Functions
// ========================================
async function loadAttendancePage() {
    const token = getToken();
    const user = getUser();

    if (!token || !user) {
        window.location.href = '/login';
        return;
    }

    // Get subject from URL
    const pathParts = window.location.pathname.split('/');
    const mataKuliah = decodeURIComponent(pathParts[pathParts.length - 1]);

    // Display subject name and date
    const subjectNameEl = document.getElementById('subjectName');
    const dateDisplayEl = document.getElementById('dateDisplay');

    if (subjectNameEl) subjectNameEl.textContent = mataKuliah;
    if (dateDisplayEl) dateDisplayEl.textContent = formatDate(new Date());

    // Check if already submitted
    await checkAttendanceStatus(mataKuliah);
}

async function checkAttendanceStatus(mataKuliah) {
    const token = getToken();

    try {
        const response = await fetch(`${API_BASE}/attendance/check/${encodeURIComponent(mataKuliah)}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        const data = await response.json();

        if (data.success && data.submitted) {
            showAlreadySubmitted(data.attendance);
        }
    } catch (error) {
        console.error('Failed to check attendance status:', error);
    }
}

function showAlreadySubmitted(attendance) {
    const form = document.querySelector('.attendance-form');
    if (!form) return;

    const statusClass = attendance.status.toLowerCase();
    
    form.innerHTML = `
        <div class="alert alert-success">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
            <div>
                <strong>Absensi Sudah Terisi</strong>
                <p style="margin-top: 4px; font-size: 0.875rem;">Anda sudah mengisi absensi dengan status: <span class="status-badge status-${statusClass}">${attendance.status}</span></p>
            </div>
        </div>
        <div style="text-align: center; margin-top: 1.5rem;">
            <a href="/dashboard" class="btn btn-secondary">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="19" y1="12" x2="5" y2="12"></line>
                    <polyline points="12 19 5 12 12 5"></polyline>
                </svg>
                Kembali ke Dashboard
            </a>
        </div>
    `;
}

async function submitAttendance(event) {
    event.preventDefault();

    const token = getToken();
    const user = getUser();

    // Get subject from URL
    const pathParts = window.location.pathname.split('/');
    const mataKuliah = decodeURIComponent(pathParts[pathParts.length - 1]);

    // Get selected status
    const selectedStatus = document.querySelector('input[name="status"]:checked');
    
    if (!selectedStatus) {
        showToast('Pilih status kehadiran', 'error');
        return;
    }

    showLoading();

    try {
        const response = await fetch(`${API_BASE}/attendance/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                mataKuliah,
                status: selectedStatus.value
            })
        });

        const data = await response.json();

        if (data.success) {
            showToast(data.message, 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 1500);
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast('Terjadi kesalahan pada server', 'error');
    } finally {
        hideLoading();
    }
}

// ========================================
// Page Initialization
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    const currentPage = window.location.pathname;

    // Add loading overlay to body
    const loadingOverlay = document.createElement('div');
    loadingOverlay.className = 'loading-overlay';
    loadingOverlay.innerHTML = '<div class="spinner"></div>';
    document.body.appendChild(loadingOverlay);

    // Initialize page based on current path
    if (currentPage === '/dashboard') {
        loadDashboard();
    } else if (currentPage.startsWith('/attendance/')) {
        loadAttendancePage();
    } else if (currentPage === '/register') {
        const form = document.getElementById('registerForm');
        if (form) form.addEventListener('submit', register);
    } else if (currentPage === '/login' || currentPage === '/') {
        const form = document.getElementById('loginForm');
        if (form) form.addEventListener('submit', login);
    }
});