import os

# Struktur direktori
dirs = [
    'config',
    'models',
    'routes',
    'middleware',
    'public/css',
    'public/js',
    'views'
]

# Konten file
files = {
    'package.json': '''{
  "name": "absensi-mahasiswa",
  "version": "1.0.0",
  "description": "Website Absensi Kehadiran Mahasiswa Program Studi Ilmu Komputer",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js"
  },
  "dependencies": {
    "bcryptjs": "^2.4.3",
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "jsonwebtoken": "^9.0.2",
    "mongoose": "^8.0.3"
  },
  "devDependencies": {
    "nodemon": "^3.0.2"
  }
}''',

    'server.js': '''require('dotenv').config();
const express = require('express');
const cors = require('cors');
const path = require('path');
const connectDB = require('./config/database');

const app = express();

// Connect to MongoDB
connectDB();

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// Routes
app.use('/api/auth', require('./routes/authRoutes'));
app.use('/api/attendance', require('./routes/attendanceRoutes'));

// Serve HTML pages
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'views', 'login.html'));
});

app.get('/register', (req, res) => {
    res.sendFile(path.join(__dirname, 'views', 'register.html'));
});

app.get('/login', (req, res) => {
    res.sendFile(path.join(__dirname, 'views', 'login.html'));
});

app.get('/dashboard', (req, res) => {
    res.sendFile(path.join(__dirname, 'views', 'dashboard.html'));
});

app.get('/attendance/:mataKuliah', (req, res) => {
    res.sendFile(path.join(__dirname, 'views', 'attendance.html'));
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`🚀 Server berjalan di http://localhost:${PORT}`);
});''',

    '.env': '''PORT=3000
MONGODB_URI=mongodb://localhost:27017/absensi_mahasiswa
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production-2024''',

    'config/database.js': '''const mongoose = require('mongoose');

const connectDB = async () => {
    try {
        const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/absensi_mahasiswa';
        await mongoose.connect(mongoURI);
        console.log('✅ MongoDB Connected Successfully');
    } catch (error) {
        console.error('❌ MongoDB Connection Error:', error.message);
        process.exit(1);
    }
};

module.exports = connectDB;''',

    'models/User.js': '''const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');

const userSchema = new mongoose.Schema({
    npm: {
        type: String,
        required: true,
        unique: true,
        trim: true
    },
    nama: {
        type: String,
        required: true,
        trim: true
    },
    password: {
        type: String,
        required: true
    },
    createdAt: {
        type: Date,
        default: Date.now
    }
});

// Hash password before saving
userSchema.pre('save', async function(next) {
    if (!this.isModified('password')) return next();
    const salt = await bcrypt.genSalt(10);
    this.password = await bcrypt.hash(this.password, salt);
    next();
});

// Compare password method
userSchema.methods.comparePassword = async function(candidatePassword) {
    return await bcrypt.compare(candidatePassword, this.password);
};

module.exports = mongoose.model('User', userSchema);''',

    'models/Attendance.js': '''const mongoose = require('mongoose');

const attendanceSchema = new mongoose.Schema({
    npm: {
        type: String,
        required: true
    },
    nama: {
        type: String,
        required: true
    },
    mataKuliah: {
        type: String,
        required: true
    },
    status: {
        type: String,
        required: true,
        enum: ['Hadir', 'Izin', 'Sakit']
    },
    tanggal: {
        type: Date,
        default: Date.now
    }
});

// Compound index to ensure one attendance per day per subject
attendanceSchema.index({ npm: 1, mataKuliah: 1, tanggal: 1 }, { unique: true });

module.exports = mongoose.model('Attendance', attendanceSchema);''',

    'routes/authRoutes.js': '''const express = require('express');
const router = express.Router();
const jwt = require('jsonwebtoken');
const User = require('../models/User');

const JWT_SECRET = process.env.JWT_SECRET || 'your-super-secret-key-change-in-production';

// Register
router.post('/register', async (req, res) => {
    try {
        const { npm, nama, password } = req.body;

        // Validation
        if (!npm || !nama || !password) {
            return res.status(400).json({ 
                success: false, 
                message: 'Semua field harus diisi' 
            });
        }

        // Check if NPM already exists
        const existingUser = await User.findOne({ npm });
        if (existingUser) {
            return res.status(400).json({ 
                success: false, 
                message: 'NPM sudah terdaftar' 
            });
        }

        // Create new user
        const user = new User({ npm, nama, password });
        await user.save();

        res.status(201).json({ 
            success: true, 
            message: 'Registrasi berhasil! Silakan login.' 
        });
    } catch (error) {
        console.error('Register error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

// Login
router.post('/login', async (req, res) => {
    try {
        const { npm, password } = req.body;

        // Validation
        if (!npm || !password) {
            return res.status(400).json({ 
                success: false, 
                message: 'NPM dan password harus diisi' 
            });
        }

        // Find user
        const user = await User.findOne({ npm });
        if (!user) {
            return res.status(401).json({ 
                success: false, 
                message: 'NPM atau password salah' 
            });
        }

        // Compare password
        const isMatch = await user.comparePassword(password);
        if (!isMatch) {
            return res.status(401).json({ 
                success: false, 
                message: 'NPM atau password salah' 
            });
        }

        // Generate JWT token
        const token = jwt.sign(
            { userId: user._id, npm: user.npm, nama: user.nama },
            JWT_SECRET,
            { expiresIn: '24h' }
        );

        res.json({ 
            success: true, 
            message: 'Login berhasil',
            token,
            user: {
                npm: user.npm,
                nama: user.nama
            }
        });
    } catch (error) {
        console.error('Login error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

// Verify Token
router.get('/verify', async (req, res) => {
    try {
        const token = req.headers.authorization?.split(' ')[1];
        
        if (!token) {
            return res.status(401).json({ 
                success: false, 
                message: 'Token tidak ditemukan' 
            });
        }

        const decoded = jwt.verify(token, JWT_SECRET);
        const user = await User.findById(decoded.userId).select('-password');

        if (!user) {
            return res.status(401).json({ 
                success: false, 
                message: 'User tidak ditemukan' 
            });
        }

        res.json({ 
            success: true, 
            user 
        });
    } catch (error) {
        res.status(401).json({ 
            success: false, 
            message: 'Token tidak valid' 
        });
    }
});

module.exports = router;''',

    'routes/attendanceRoutes.js': '''const express = require('express');
const router = express.Router();
const Attendance = require('../models/Attendance');
const authMiddleware = require('../middleware/authMiddleware');

// Get all subjects
const mataKuliahList = [
    'Pendidikan Pancasila',
    'Basis Data',
    'Teori Struktur Data',
    'Bahasa Inggris',
    'Logika Matematika',
    'Pendidikan Agama Katolik',
    'Aljabar Linear',
    'Pendidikan Agama Islam',
    'Pendidikan Protestan',
    'Praktikum Struktur Data',
    'Organisasi dan Arsitektur Komputer'
];

// Get all subjects
router.get('/subjects', (req, res) => {
    res.json({ 
        success: true, 
        subjects: mataKuliahList 
    });
});

// Submit attendance
router.post('/submit', authMiddleware, async (req, res) => {
    try {
        const { mataKuliah, status } = req.body;
        const { npm, nama } = req.user;

        // Validation
        if (!mataKuliah || !status) {
            return res.status(400).json({ 
                success: false, 
                message: 'Mata kuliah dan status harus diisi' 
            });
        }

        // Check if subject exists
        if (!mataKuliahList.includes(mataKuliah)) {
            return res.status(400).json({ 
                success: false, 
                message: 'Mata kuliah tidak valid' 
            });
        }

        // Check if already submitted today
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        const existingAttendance = await Attendance.findOne({
            npm,
            mataKuliah,
            tanggal: { $gte: today, $lt: tomorrow }
        });

        if (existingAttendance) {
            return res.status(400).json({ 
                success: false, 
                message: 'Anda sudah mengisi absensi untuk mata kuliah ini hari ini' 
            });
        }

        // Create attendance record
        const attendance = new Attendance({
            npm,
            nama,
            mataKuliah,
            status
        });

        await attendance.save();

        res.status(201).json({ 
            success: true, 
            message: 'Absensi berhasil disimpan' 
        });
    } catch (error) {
        console.error('Submit attendance error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

// Get attendance history
router.get('/history', authMiddleware, async (req, res) => {
    try {
        const { npm } = req.user;

        const history = await Attendance.find({ npm })
            .sort({ tanggal: -1 });

        res.json({ 
            success: true, 
            history 
        });
    } catch (error) {
        console.error('Get history error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

// Check if attendance already submitted for a subject today
router.get('/check/:mataKuliah', authMiddleware, async (req, res) => {
    try {
        const { npm } = req.user;
        const { mataKuliah } = req.params;

        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        const existingAttendance = await Attendance.findOne({
            npm,
            mataKuliah,
            tanggal: { $gte: today, $lt: tomorrow }
        });

        res.json({ 
            success: true, 
            submitted: !!existingAttendance,
            attendance: existingAttendance || null
        });
    } catch (error) {
        console.error('Check attendance error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

// Get today's attendance status for all subjects
router.get('/today', authMiddleware, async (req, res) => {
    try {
        const { npm } = req.user;

        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        const todayAttendance = await Attendance.find({
            npm,
            tanggal: { $gte: today, $lt: tomorrow }
        });

        res.json({ 
            success: true, 
            todayAttendance 
        });
    } catch (error) {
        console.error('Get today attendance error:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Terjadi kesalahan pada server' 
        });
    }
});

module.exports = router;''',

    'middleware/authMiddleware.js': '''const jwt = require('jsonwebtoken');

const JWT_SECRET = process.env.JWT_SECRET || 'your-super-secret-key-change-in-production';

const authMiddleware = (req, res, next) => {
    try {
        const authHeader = req.headers.authorization;
        
        if (!authHeader || !authHeader.startsWith('Bearer ')) {
            return res.status(401).json({ 
                success: false, 
                message: 'Akses ditolak. Token tidak ditemukan.' 
            });
        }

        const token = authHeader.split(' ')[1];
        
        const decoded = jwt.verify(token, JWT_SECRET);
        req.user = decoded;
        
        next();
    } catch (error) {
        return res.status(401).json({ 
            success: false, 
            message: 'Token tidak valid atau sudah kedaluwarsa' 
        });
    }
};

module.exports = authMiddleware;''',

    'public/css/style.css': '''/* ========================================
   CSS Variables & Reset
======================================== */
:root {
    --bg-primary: #0a0f1c;
    --bg-secondary: #111827;
    --bg-card: #1a2235;
    --bg-card-hover: #222d45;
    --text-primary: #f0f4ff;
    --text-secondary: #8892a8;
    --text-muted: #5a6478;
    --accent: #00d4aa;
    --accent-glow: rgba(0, 212, 170, 0.3);
    --accent-secondary: #3b82f6;
    --danger: #ef4444;
    --warning: #f59e0b;
    --success: #10b981;
    --border: rgba(255, 255, 255, 0.08);
    --shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    --radius: 16px;
    --radius-sm: 10px;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

html {
    scroll-behavior: smooth;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    min-height: 100vh;
    line-height: 1.6;
    overflow-x: hidden;
}

/* Background Animation */
.bg-pattern {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: -1;
    overflow: hidden;
}

.bg-pattern::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: 
        radial-gradient(circle at 20% 80%, rgba(0, 212, 170, 0.08) 0%, transparent 50%),
        radial-gradient(circle at 80% 20%, rgba(59, 130, 246, 0.08) 0%, transparent 50%),
        radial-gradient(circle at 40% 40%, rgba(139, 92, 246, 0.05) 0%, transparent 40%);
    animation: bgFloat 20s ease-in-out infinite;
}

@keyframes bgFloat {
    0%, 100% { transform: translate(0, 0) rotate(0deg); }
    33% { transform: translate(2%, 2%) rotate(1deg); }
    66% { transform: translate(-1%, 1%) rotate(-1deg); }
}

/* Grid Pattern Overlay */
.grid-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: 
        linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 60px 60px;
    z-index: -1;
    opacity: 0.5;
}

/* ========================================
   Typography
======================================== */
h1 {
    font-size: clamp(2rem, 5vw, 3rem);
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, var(--text-primary) 0%, var(--accent) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

h2 {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 1rem;
}

h3 {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--text-primary);
}

/* ========================================
   Layout Components
======================================== */
.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

/* ========================================
   Header & Navigation
======================================== */
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.5rem 0;
    margin-bottom: 2rem;
    border-bottom: 1px solid var(--border);
}

.logo {
    display: flex;
    align-items: center;
    gap: 12px;
}

.logo-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg, var(--accent), var(--accent-secondary));
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 1.2rem;
    color: white;
    box-shadow: 0 4px 20px var(--accent-glow);
}

.logo-text {
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--text-primary);
}

.logo-text span {
    color: var(--accent);
}

.user-info {
    display: flex;
    align-items: center;
    gap: 1rem;
}

.user-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 16px;
    background: var(--bg-card);
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
}

.user-avatar {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, var(--accent), var(--accent-secondary));
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    font-size: 0.875rem;
}

.user-details {
    display: flex;
    flex-direction: column;
}

.user-name {
    font-weight: 600;
    font-size: 0.875rem;
    color: var(--text-primary);
}

.user-npm {
    font-size: 0.75rem;
    color: var(--text-secondary);
}

/* ========================================
   Buttons
======================================== */
.btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 14px 28px;
    border: none;
    border-radius: var(--radius-sm);
    font-family: inherit;
    font-size: 0.9375rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    text-decoration: none;
    position: relative;
    overflow: hidden;
}

.btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.btn:hover::before {
    left: 100%;
}

.btn-primary {
    background: linear-gradient(135deg, var(--accent), #00b894);
    color: var(--bg-primary);
    box-shadow: 0 4px 20px var(--accent-glow);
}

.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px var(--accent-glow);
}

.btn-secondary {
    background: var(--bg-card);
    color: var(--text-primary);
    border: 1px solid var(--border);
}

.btn-secondary:hover {
    background: var(--bg-card-hover);
    border-color: var(--accent);
}

.btn-danger {
    background: linear-gradient(135deg, var(--danger), #dc2626);
    color: white;
}

.btn-danger:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(239, 68, 68, 0.3);
}

.btn-full {
    width: 100%;
}

.btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none !important;
}

/* ========================================
   Form Elements
======================================== */
.form-group {
    margin-bottom: 1.5rem;
}

.form-label {
    display: block;
    margin-bottom: 8px;
    font-weight: 500;
    color: var(--text-secondary);
    font-size: 0.875rem;
}

.form-input {
    width: 100%;
    padding: 14px 18px;
    background: var(--bg-card);
    border: 2px solid var(--border);
    border-radius: var(--radius-sm);
    color: var(--text-primary);
    font-family: inherit;
    font-size: 1rem;
    transition: all 0.3s ease;
}

.form-input:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 4px var(--accent-glow);
    background: var(--bg-card-hover);
}

.form-input::placeholder {
    color: var(--text-muted);
}

/* Radio Button Styling */
.radio-group {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.radio-option {
    position: relative;
}

.radio-option input[type="radio"] {
    position: absolute;
    opacity: 0;
    cursor: pointer;
}

.radio-label {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 18px 24px;
    background: var(--bg-card);
    border: 2px solid var(--border);
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all 0.3s ease;
}

.radio-label:hover {
    border-color: rgba(255, 255, 255, 0.15);
    background: var(--bg-card-hover);
}

.radio-option input[type="radio"]:checked + .radio-label {
    border-color: var(--accent);
    background: rgba(0, 212, 170, 0.1);
}

.radio-circle {
    width: 24px;
    height: 24px;
    border: 2px solid var(--text-muted);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s ease;
    flex-shrink: 0;
}

.radio-option input[type="radio"]:checked + .radio-label .radio-circle {
    border-color: var(--accent);
    background: var(--accent);
}

.radio-circle::after {
    content: '';
    width: 8px;
    height: 8px;
    background: var(--bg-primary);
    border-radius: 50%;
    opacity: 0;
    transform: scale(0);
    transition: all 0.2s ease;
}

.radio-option input[type="radio"]:checked + .radio-label .radio-circle::after {
    opacity: 1;
    transform: scale(1);
}

.radio-content {
    flex: 1;
}

.radio-title {
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 2px;
}

.radio-desc {
    font-size: 0.8125rem;
    color: var(--text-secondary);
}

/* Status-specific colors */
.radio-option.hadir .radio-label:hover,
.radio-option.hadir input[type="radio"]:checked + .radio-label {
    border-color: var(--success);
    background: rgba(16, 185, 129, 0.1);
}

.radio-option.hadir input[type="radio"]:checked + .radio-label .radio-circle {
    border-color: var(--success);
    background: var(--success);
}

.radio-option.izin .radio-label:hover,
.radio-option.izin input[type="radio"]:checked + .radio-label {
    border-color: var(--warning);
    background: rgba(245, 158, 11, 0.1);
}

.radio-option.izin input[type="radio"]:checked + .radio-label .radio-circle {
    border-color: var(--warning);
    background: var(--warning);
}

.radio-option.sakit .radio-label:hover,
.radio-option.sakit input[type="radio"]:checked + .radio-label {
    border-color: var(--danger);
    background: rgba(239, 68, 68, 0.1);
}

.radio-option.sakit input[type="radio"]:checked + .radio-label .radio-circle {
    border-color: var(--danger);
    background: var(--danger);
}

/* ========================================
   Cards
======================================== */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2rem;
    box-shadow: var(--shadow);
    transition: all 0.3s ease;
}

.card:hover {
    border-color: rgba(255, 255, 255, 0.12);
    transform: translateY(-2px);
}

.auth-card {
    width: 100%;
    max-width: 440px;
    margin: 0 auto;
    position: relative;
    overflow: hidden;
}

.auth-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, var(--accent), var(--accent-secondary));
}

/* Subject Cards */
.subject-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.subject-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 4px;
    height: 100%;
    background: linear-gradient(180deg, var(--accent), var(--accent-secondary));
    opacity: 0;
    transition: opacity 0.3s ease;
}

.subject-card:hover {
    border-color: rgba(0, 212, 170, 0.3);
    transform: translateX(4px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
}

.subject-card:hover::before {
    opacity: 1;
}

.subject-card.completed {
    border-color: var(--success);
    background: rgba(16, 185, 129, 0.05);
}

.subject-card.completed::before {
    opacity: 1;
    background: var(--success);
}

.subject-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 1rem;
}

.subject-name {
    font-weight: 600;
    color: var(--text-primary);
    font-size: 1rem;
}

.subject-badge {
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
}

.badge-success {
    background: rgba(16, 185, 129, 0.15);
    color: var(--success);
}

.badge-pending {
    background: rgba(245, 158, 11, 0.15);
    color: var(--warning);
}

/* ========================================
   Auth Pages
======================================== */
.auth-container {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 2rem;
}

.auth-header {
    text-align: center;
    margin-bottom: 2rem;
}

.auth-header h1 {
    margin-bottom: 0.5rem;
}

.auth-header p {
    color: var(--text-secondary);
}

.auth-footer {
    text-align: center;
    margin-top: 1.5rem;
    padding-top: 1.5rem;
    border-top: 1px solid var(--border);
}

.auth-footer a {
    color: var(--accent);
    text-decoration: none;
    font-weight: 500;
    transition: color 0.3s ease;
}

.auth-footer a:hover {
    color: var(--accent-secondary);
    text-decoration: underline;
}

/* ========================================
   Dashboard
======================================== */
.dashboard-header {
    text-align: center;
    margin-bottom: 3rem;
}

.dashboard-header p {
    color: var(--text-secondary);
    margin-top: 0.5rem;
}

.subjects-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 1rem;
    margin-bottom: 3rem;
}

.section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5rem;
}

/* History Table */
.history-container {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
}

.history-table {
    width: 100%;
    border-collapse: collapse;
}

.history-table th,
.history-table td {
    padding: 1rem 1.5rem;
    text-align: left;
    border-bottom: 1px solid var(--border);
}

.history-table th {
    background: rgba(0, 0, 0, 0.2);
    font-weight: 600;
    color: var(--text-secondary);
    font-size: 0.8125rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.history-table tr:last-child td {
    border-bottom: none;
}

.history-table tr:hover td {
    background: rgba(255, 255, 255, 0.02);
}

.status-badge {
    display: inline-flex;
    align-items: center;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 0.8125rem;
    font-weight: 600;
}

.status-hadir {
    background: rgba(16, 185, 129, 0.15);
    color: var(--success);
}

.status-izin {
    background: rgba(245, 158, 11, 0.15);
    color: var(--warning);
}

.status-sakit {
    background: rgba(239, 68, 68, 0.15);
    color: var(--danger);
}

.empty-state {
    text-align: center;
    padding: 3rem;
    color: var(--text-secondary);
}

.empty-state svg {
    width: 64px;
    height: 64px;
    margin-bottom: 1rem;
    opacity: 0.5;
}

/* ========================================
   Attendance Page
======================================== */
.attendance-header {
    margin-bottom: 2rem;
}

.back-link {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: var(--text-secondary);
    text-decoration: none;
    font-size: 0.875rem;
    margin-bottom: 1rem;
    transition: color 0.3s ease;
}

.back-link:hover {
    color: var(--accent);
}

.subject-info {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    margin-bottom: 2rem;
}

.subject-info h2 {
    margin-bottom: 0.5rem;
}

.date-display {
    color: var(--text-secondary);
    font-size: 0.875rem;
}

.attendance-form {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2rem;
}

.form-actions {
    display: flex;
    gap: 1rem;
    margin-top: 2rem;
    padding-top: 2rem;
    border-top: 1px solid var(--border);
}

/* ========================================
   Alerts & Messages
======================================== */
.alert {
    padding: 1rem 1.5rem;
    border-radius: var(--radius-sm);
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 12px;
}

.alert-success {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: var(--success);
}

.alert-error {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: var(--danger);
}

.alert-warning {
    background: rgba(245, 158, 11, 0.15);
    border: 1px solid rgba(245, 158, 11, 0.3);
    color: var(--warning);
}

/* Toast Notifications */
.toast-container {
    position: fixed;
    top: 24px;
    right: 24px;
    z-index: 1000;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.toast {
    padding: 1rem 1.5rem;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    box-shadow: var(--shadow);
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 300px;
    animation: slideIn 0.3s ease;
}

.toast.success {
    border-color: var(--success);
}

.toast.error {
    border-color: var(--danger);
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateX(100%);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

/* ========================================
   Loading States
======================================== */
.loading-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(10, 15, 28, 0.9);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
    opacity: 0;
    visibility: hidden;
    transition: all 0.3s ease;
}

.loading-overlay.active {
    opacity: 1;
    visibility: visible;
}

.spinner {
    width: 48px;
    height: 48px;
    border: 4px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* ========================================
   Animations
======================================== */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.animate-in {
    animation: fadeInUp 0.5s ease forwards;
}

.delay-1 { animation-delay: 0.1s; }
.delay-2 { animation-delay: 0.2s; }
.delay-3 { animation-delay: 0.3s; }
.delay-4 { animation-delay: 0.4s; }

/* ========================================
   Responsive Design
======================================== */
@media (max-width: 768px) {
    .container {
        padding: 1rem;
    }

    .header {
        flex-direction: column;
        gap: 1rem;
        text-align: center;
    }

    .user-info {
        width: 100%;
        justify-content: center;
    }

    .subjects-grid {
        grid-template-columns: 1fr;
    }

    .history-table {
        display: block;
        overflow-x: auto;
    }

    .form-actions {
        flex-direction: column;
    }

    .radio-label {
        padding: 14px 18px;
    }

    .auth-card {
        padding: 1.5rem;
    }

    h1 {
        font-size: 1.75rem;
    }
}

@media (max-width: 480px) {
    .subject-header {
        flex-direction: column;
        gap: 0.5rem;
    }

    .user-badge {
        padding: 8px 12px;
    }

    .btn {
        padding: 12px 20px;
        font-size: 0.875rem;
    }
}

/* ========================================
   Scrollbar Styling
======================================== */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
    background: var(--bg-card);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--text-muted);
}

/* ========================================
   Selection Styling
======================================== */
::selection {
    background: var(--accent);
    color: var(--bg-primary);
}''',
}

# Tambahkan file JS dan HTML ke dictionary 'files' agar kode tidak terlalu panjang di tampilan
# File JS
files['public/js/main.js'] = '''// ========================================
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
                <span class="subject-badge badge-pending" id="badge-${subject.replace(/\\s+/g, '-')}">Belum Absen</span>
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
        const badgeId = `badge-${att.mataKuliah.replace(/\\s+/g, '-')}`;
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
});'''

# File HTML
files['views/login.html'] = '''<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - Absensi Mahasiswa</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/css/style.css">
</head>
<body>
    <div class="bg-pattern"></div>
    <div class="grid-overlay"></div>

    <div class="auth-container">
        <div class="auth-card card animate-in">
            <div class="auth-header">
                <div class="logo" style="justify-content: center; margin-bottom: 1.5rem;">
                    <div class="logo-icon">AK</div>
                </div>
                <h1>Selamat Datang</h1>
                <p>Silakan login untuk mengakses sistem absensi</p>
            </div>

            <form id="loginForm">
                <div class="form-group">
                    <label class="form-label" for="npm">NPM (Nomor Pokok Mahasiswa)</label>
                    <input 
                        type="text" 
                        id="npm" 
                        name="npm" 
                        class="form-input" 
                        placeholder="Masukkan NPM Anda"
                        required
                        autocomplete="username"
                    >
                </div>

                <div class="form-group">
                    <label class="form-label" for="password">Password</label>
                    <input 
                        type="password" 
                        id="password" 
                        name="password" 
                        class="form-input" 
                        placeholder="Masukkan password Anda"
                        required
                        autocomplete="current-password"
                    >
                </div>

                <button type="submit" class="btn btn-primary btn-full">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"></path>
                        <polyline points="10 17 15 12 10 7"></polyline>
                        <line x1="15" y1="12" x2="3" y2="12"></line>
                    </svg>
                    Masuk
                </button>
            </form>

            <div class="auth-footer">
                <p>Belum punya akun? <a href="/register">Daftar di sini</a></p>
            </div>
        </div>
    </div>

    <script src="/js/main.js"></script>
</body>
</html>'''

files['views/register.html'] = '''<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register - Absensi Mahasiswa</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/css/style.css">
</head>
<body>
    <div class="bg-pattern"></div>
    <div class="grid-overlay"></div>

    <div class="auth-container">
        <div class="auth-card card animate-in">
            <div class="auth-header">
                <div class="logo" style="justify-content: center; margin-bottom: 1.5rem;">
                    <div class="logo-icon">AK</div>
                </div>
                <h1>Daftar Akun</h1>
                <p>Buat akun untuk mengakses sistem absensi</p>
            </div>

            <form id="registerForm">
                <div class="form-group">
                    <label class="form-label" for="npm">NPM (Nomor Pokok Mahasiswa)</label>
                    <input 
                        type="text" 
                        id="npm" 
                        name="npm" 
                        class="form-input" 
                        placeholder="Masukkan NPM Anda"
                        required
                    >
                </div>

                <div class="form-group">
                    <label class="form-label" for="nama">Nama Lengkap</label>
                    <input 
                        type="text" 
                        id="nama" 
                        name="nama" 
                        class="form-input" 
                        placeholder="Masukkan nama lengkap"
                        required
                    >
                </div>

                <div class="form-group">
                    <label class="form-label" for="password">Password</label>
                    <input 
                        type="password" 
                        id="password" 
                        name="password" 
                        class="form-input" 
                        placeholder="Buat password"
                        required
                        minlength="6"
                    >
                </div>

                <div class="form-group">
                    <label class="form-label" for="confirmPassword">Konfirmasi Password</label>
                    <input 
                        type="password" 
                        id="confirmPassword" 
                        name="confirmPassword" 
                        class="form-input" 
                        placeholder="Ulangi password"
                        required
                    >
                </div>

                <button type="submit" class="btn btn-primary btn-full">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                        <circle cx="8.5" cy="7" r="4"></circle>
                        <line x1="20" y1="8" x2="20" y2="14"></line>
                        <line x1="23" y1="11" x2="17" y2="11"></line>
                    </svg>
                    Daftar
                </button>
            </form>

            <div class="auth-footer">
                <p>Sudah punya akun? <a href="/login">Login di sini</a></p>
            </div>
        </div>
    </div>

    <script src="/js/main.js"></script>
</body>
</html>'''

files['views/dashboard.html'] = '''<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard - Absensi Mahasiswa</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/css/style.css">
</head>
<body>
    <div class="bg-pattern"></div>
    <div class="grid-overlay"></div>

    <div class="container">
        <!-- Header -->
        <header class="header animate-in">
            <div class="logo">
                <div class="logo-icon">AK</div>
                <span class="logo-text">Absensi <span>Komputer</span></span>
            </div>
            <div class="user-info">
                <div class="user-badge">
                    <div class="user-avatar">U</div>
                    <div class="user-details">
                        <span class="user-name">Loading...</span>
                        <span class="user-npm">NPM: -</span>
                    </div>
                </div>
                <button onclick="logout()" class="btn btn-secondary" style="padding: 10px 16px;">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
                        <polyline points="16 17 21 12 16 7"></polyline>
                        <line x1="21" y1="12" x2="9" y2="12"></line>
                    </svg>
                    Logout
                </button>
            </div>
        </header>

        <!-- Dashboard Header -->
        <div class="dashboard-header animate-in delay-1">
            <h1>Dashboard Absensi</h1>
            <p>Selamat datang, <strong id="dashboardNama">Mahasiswa</strong>. Pilih mata kuliah untuk mengisi absensi.</p>
        </div>

        <!-- Subjects Section -->
        <section class="animate-in delay-2">
            <div class="section-header">
                <h2>Daftar Mata Kuliah</h2>
            </div>
            <div id="subjectsContainer" class="subjects-grid">
                <!-- Subjects will be loaded here -->
            </div>
        </section>

        <!-- History Section -->
        <section class="animate-in delay-3" style="margin-top: 2rem;">
            <div class="section-header">
                <h2>Riwayat Absensi</h2>
            </div>
            <div id="historyContainer" class="history-container">
                <table class="history-table">
                    <thead>
                        <tr>
                            <th>Mata Kuliah</th>
                            <th>Tanggal</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody id="historyTableBody">
                        <!-- History will be loaded here -->
                    </tbody>
                </table>
            </div>
        </section>
    </div>

    <script src="/js/main.js"></script>
</body>
</html>'''

files['views/attendance.html'] = '''<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Isi Absensi - Absensi Mahasiswa</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/css/style.css">
</head>
<body>
    <div class="bg-pattern"></div>
    <div class="grid-overlay"></div>

    <div class="container">
        <!-- Header -->
        <header class="header animate-in">
            <div class="logo">
                <div class="logo-icon">AK</div>
                <span class="logo-text">Absensi <span>Komputer</span></span>
            </div>
        </header>

        <!-- Attendance Content -->
        <div class="attendance-header animate-in delay-1">
            <a href="/dashboard" class="back-link">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="19" y1="12" x2="5" y2="12"></line>
                    <polyline points="12 19 5 12 12 5"></polyline>
                </svg>
                Kembali ke Dashboard
            </a>

            <div class="subject-info">
                <h2 id="subjectName">Loading...</h2>
                <p class="date-display" id="dateDisplay">-</p>
            </div>
        </div>

        <form id="attendanceForm" class="attendance-form animate-in delay-2" onsubmit="submitAttendance(event)">
            <h3 style="margin-bottom: 1.5rem;">Pilih Status Kehadiran</h3>

            <div class="radio-group">
                <div class="radio-option hadir">
                    <input type="radio" id="statusHadir" name="status" value="Hadir" required>
                    <label class="radio-label" for="statusHadir">
                        <div class="radio-circle"></div>
                        <div class="radio-content">
                            <div class="radio-title">Hadir</div>
                            <div class="radio-desc">Mahasiswa hadir di kelas</div>
                        </div>
                    </label>
                </div>

                <div class="radio-option izin">
                    <input type="radio" id="statusIzin" name="status" value="Izin">
                    <label class="radio-label" for="statusIzin">
                        <div class="radio-circle"></div>
                        <div class="radio-content">
                            <div class="radio-title">Izin</div>
                            <div class="radio-desc">Mahasiswa izin tidak hadir</div>
                        </div>
                    </label>
                </div>

                <div class="radio-option sakit">
                    <input type="radio" id="statusSakit" name="status" value="Sakit">
                    <label class="radio-label" for="statusSakit">
                        <div class="radio-circle"></div>
                        <div class="radio-content">
                            <div class="radio-title">Sakit</div>
                            <div class="radio-desc">Mahasiswa tidak hadir karena sakit</div>
                        </div>
                    </label>
                </div>
            </div>

            <div class="form-actions">
                <a href="/dashboard" class="btn btn-secondary">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="18" y1="6" x2="6" y2="18"></line>
                        <line x1="6" y1="6" x2="18" y2="18"></line>
                    </svg>
                    Batal
                </a>
                <button type="submit" class="btn btn-primary">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                        <polyline points="22 4 12 14.01 9 11.01"></polyline>
                    </svg>
                    Simpan Absensi
                </button>
            </div>
        </form>
    </div>

    <script src="/js/main.js"></script>
</body>
</html>'''

def create_project():
    print("Memulai pembuatan project...")
    
    # Buat direktori
    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)
        print(f"Folder dibuat: {dir_path}")
    
    # Buat file
    for file_path, content in files.items():
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"File dibuat: {file_path}")
    
    print("\n" + "="*50)
    print("✅ Project berhasil dibuat!")
    print("="*50)
    print("\nLangkah selanjutnya:")
    print("1. Pastikan MongoDB sudah berjalan")
    print("2. Jalankan: npm install")
    print("3. Jalankan: npm start")
    print("4. Buka browser: http://localhost:3000")

if __name__ == "__main__":
    create_project()