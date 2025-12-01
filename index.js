// server/index.js
import express from "express";
import cors from "cors";
import fs from "fs";
import path from "path";

const app = express();
const PORT = 5000;

// Enable CORS (so React frontend can talk to this API)
app.use(cors());
app.use(express.json());

// Get absolute path (for local JSON files)
const __dirname = path.resolve();

// --- API ROUTES ---

// 1️⃣ Site Settings
app.get("/api/settings", (req, res) => {
  const settings = JSON.parse(
    fs.readFileSync(path.join(__dirname, "data/settings.json"))
  );
  res.json(settings);
});

// 2️⃣ Artworks
app.get("/api/artworks", (req, res) => {
  const artworks = JSON.parse(
    fs.readFileSync(path.join(__dirname, "data/artworks.json"))
  );
  res.json(artworks);
});

// 3️⃣ Testimonials
app.get("/api/testimonials", (req, res) => {
  const testimonials = JSON.parse(
    fs.readFileSync(path.join(__dirname, "data/testimonials.json"))
  );
  res.json(testimonials);
});

// Start server
app.listen(PORT, () => {
  console.log(`✅ Server running on http://localhost:${PORT}`);
});
