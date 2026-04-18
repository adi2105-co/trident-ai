const express = require('express');
const multer = require('multer');
const fs = require('fs');
const path = require('path');
const mongoose = require('mongoose'); // Add this for the connection log

const app = express();
const port = 5000;

// 1. MONGODB CONNECTION & LOGGING
// This is what puts the green tick in your terminal
const mongoURI = "mongodb://127.0.0.1:27017/trident_db";
mongoose.connect(mongoURI)
    .then(() => console.log("🍃 MongoDB Connected ✅"))
    .catch(err => console.log("❌ MongoDB Connection Error:", err));

// 2. AUTO-CREATE UPLOADS FOLDER
const dir = './uploads';
if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir);
}

const upload = multer({ dest: 'uploads/' });

app.post('/api/start-job', upload.single('dataset'), async (req, res) => {
    try {
        const file = req.file;
        if (!file) return res.status(400).send("No file uploaded.");

        console.log(`🚀 [Gateway] Received: ${file.originalname}`);
        res.status(200).json({ message: "Data received", file: file.path });
    } catch (error) {
        res.status(500).send("Error: " + error.message);
    }
});

app.listen(port, () => {
    console.log(`🚀 Trident Node.js Gateway running on port ${port}`);
});