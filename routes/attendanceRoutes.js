const express = require('express');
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

module.exports = router;