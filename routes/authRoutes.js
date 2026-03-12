const express = require('express');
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

module.exports = router;