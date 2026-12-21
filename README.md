# ☕ The Café Companion (Python + Google Gemini AI)

A smart, connected café platform powered by **Google Gemini 2.5 Flash** and **Python (FastAPI)**, designed to elevate the café experience for both customers and café teams.

Built for the challenge: **"The Café Companion — Design a smarter café experience powered by AI"**.

---

## 🌟 The 5 Challenge Pillars in Python

| Pillar | Solution in The Café Companion | Powered By |
| :--- | :--- | :--- |
| **1. Smarter Ordering** | Conversational AI Barista that takes freeform orders (*"iced flat white with oat milk & a warm croissant"*), handles custom modifications, and automatically populates the visual order tray via structured output. | **Python + Google Gemini 2.5 Flash** (`google-genai` SDK) |
| **2. Better Waits** | Real-time queue tracker with dynamic wait time estimation based on open orders, item complexity, and live step-by-step brewing progress (*Received ➔ Brewing ➔ Ready*). | Dynamic Queue Depth Estimator + Stepper UI |
| **3. Discovery** | Personalized flavor pairings & recommendations based on the customer's mood (*"Deep Focus"*, *"Calm & Chill"*, *"Morning Boost"*), time of day, and dietary needs. | **Gemini AI Sommelier Prompting in Python** |
| **4. Connect People** | An opt-in **Café Community Lounge** where patrons check in their table and what they're working on. Users can generate natural, pressure-free AI icebreakers to spark conversations. | **Gemini Social Connector in Python** |
| **5. Understand the Room** | Live room pulse checks (vibe, noise, temperature, acoustics). Aggregated and analyzed by Gemini to generate real-time actionable tips for baristas on shift. | **Gemini Sentiment Analysis Engine in Python** |

---

## 🖥️ Two Integrated Perspectives

1. **Customer View:**
   * Interactive craft menu with category & mood filters
   * AI Barista Companion chat modal
   * Live Order Tracker & Wait countdown
   * Café Community & Icebreaker generator
   * 1-tap room sentiment feedback

2. **Barista Kitchen Display System (KDS):**
   * Live kanban columns (*Incoming*, *Brewing*, *Ready*)
   * Highlighted drink customizations (milk choice, sweetness, notes)
   * Real-time wait time calculator
   * Gemini Atmosphere Insights card with live staff action alerts

---

## 🚀 Running Locally with Python

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure your Google Gemini API Key
Add your free Gemini API key to `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
*(Get a free key at [Google AI Studio](https://aistudio.google.com/app/apikey).)*

### 3. Start the Server
```bash
python app.py
```
Open **[http://localhost:8080](http://localhost:8080)** in your browser!

---

## ☁️ Deploying to Google Cloud Run

Deploy with a single command using Google Cloud Shell or Google Cloud CLI:
```bash
gcloud run deploy cafe-companion \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY="YOUR_KEY"
```

---

## 🛠️ Tech Stack
* **Backend:** Python 3.12, FastAPI, Uvicorn
* **AI Engine:** Google Gen AI SDK (`google-genai`), Gemini 2.5 Flash
* **Frontend:** Responsive HTML5, Tailwind CSS, Lucide Icons (served directly by FastAPI)
* **Deployment:** Docker & Google Cloud Run
