const mongoose = require('mongoose');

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

module.exports = mongoose.model('Attendance', attendanceSchema);