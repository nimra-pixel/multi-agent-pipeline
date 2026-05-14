# 🤖 Multi-Agent Pipeline — Streamlit + Groq (Free)

A visual multi-agent AI pipeline using **Groq's free API** + Llama 3.
Watch three agents collaborate with real tool calling — completely free.

---

## Features

- ✅ **100% Free** — Groq free tier, no credit card needed
- 🎯 Orchestrator selects the right agents per task automatically
- 🤖 3 Agents: Researcher · Analyst · Writer
- 🔧 5 Tools: web_search · calculator · sentiment_analysis · get_current_info · format_data
- 📊 Visual step-by-step reasoning (thinking, tool calls, results)
- ⚡ Ultra-fast inference via Groq

---

## Get a Free Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (GitHub/Google login works)
3. Click **API Keys → Create API Key**
4. Copy the key (starts with `gsk_`)

---

## Quick Start (Local)

```bash
# 1. Clone / download the project
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py

# 4. Paste your Groq API key in the sidebar and run a task
```

---

## Deploy to Streamlit Cloud (Free)

1. Push this folder to a GitHub repo:
   ```bash
   git init
   git add .
   git commit -m "initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Select your repo and set `app.py` as the main file
4. Under **Settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
   *(optional — users can also paste their own key in the sidebar)*
5. Click **Deploy** — done!

---

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit UI + pipeline orchestration |
| `agents.py` | Agent definitions and system prompts |
| `tools.py` | Tool schemas (Groq format) + implementations |
| `requirements.txt` | `groq` + `streamlit` only |
| `.env.example` | API key template for local dev |

---

## Swap in Real Tools

All tools are simulated by default. Easy to upgrade:

| Tool | Free real API |
|---|---|
| `web_search` | [Tavily](https://tavily.com) free tier |
| `get_current_info` (weather) | [OpenWeatherMap](https://openweathermap.org/api) free tier |
| `get_current_info` (stock) | [Alpha Vantage](https://www.alphavantage.co) free tier |

---

## Architecture

```
User Query
    │
    ▼
Orchestrator (Llama 3) ──► picks agent sequence
    │
    ├── Researcher  → tool calls → output
    ├── Analyst     → tool calls → output  (receives Researcher output)
    └── Writer      → tool calls → FINAL   (receives all prior context)
```
