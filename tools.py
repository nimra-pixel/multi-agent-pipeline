"""
tools.py — Tool definitions in two formats:
  TOOLS      → simple list used for sidebar display
  TOOLS_GROQ → OpenAI-compatible format sent to Groq API

All implementations are pure Python — no extra API keys needed.
Swap any function with a real API call when you're ready.
"""

import math
import json
import datetime
import random

# ── Simple list for display ───────────────────────────────────────────────────
TOOLS = [
    {"name": "web_search",        "desc": "Search the web for information"},
    {"name": "calculator",        "desc": "Evaluate math expressions"},
    {"name": "sentiment_analysis","desc": "Score text sentiment"},
    {"name": "get_current_info",  "desc": "Date/time, weather, or stock data"},
    {"name": "format_data",       "desc": "Format key-value pairs into a report"},
]

# ── Groq / OpenAI tool format ─────────────────────────────────────────────────
TOOLS_GROQ = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web for information about any topic. "
                "Returns titles, URLs and snippets."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query string",
                    },
                    "num_results": {
                        "type": "integer",
                        "description": "Number of results (1-5)",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": (
                "Evaluate a mathematical expression. Supports +, -, *, /, **, "
                "sqrt(), log(), sin(), cos(), pi, e. Example: '1000*(1+0.07)**20'"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Python-syntax math expression to evaluate",
                    },
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "sentiment_analysis",
            "description": "Analyse the sentiment of a piece of text. Returns label and score.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to analyse",
                    },
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_info",
            "description": "Get current datetime, simulated weather, or simulated stock price.",
            "parameters": {
                "type": "object",
                "properties": {
                    "info_type": {
                        "type": "string",
                        "enum": ["datetime", "weather", "stock"],
                        "description": "Type of info",
                    },
                    "target": {
                        "type": "string",
                        "description": "City for weather, ticker symbol for stock",
                    },
                },
                "required": ["info_type"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "format_data",
            "description": "Format a dict of key-value pairs into a structured markdown section.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Section heading",
                    },
                    "data": {
                        "type": "object",
                        "description": "Key-value pairs to format",
                    },
                },
                "required": ["title", "data"],
            },
        },
    },
]


# ── Implementations ───────────────────────────────────────────────────────────

def _web_search(query: str, num_results: int = 3) -> dict:
    """Simulated search. Replace with Brave/Tavily/SerpAPI for real results."""
    db = {
        "ai": [
            {"title": "State of AI 2024", "url": "https://stateof.ai", "snippet": "LLMs continue rapid improvement. GPT-4o, Claude 3, Gemini Ultra lead benchmarks. Open-source models like Llama 3 close the gap fast. Multimodal capabilities now standard."},
            {"title": "AI Market Forecast 2025", "url": "https://grandviewresearch.com/ai", "snippet": "Global AI market projected at $1.8T by 2030, CAGR 37%. Key sectors: healthcare AI, autonomous vehicles, financial services automation."},
            {"title": "AI Breakthroughs 2024", "url": "https://arxiv.org/ai", "snippet": "New SOTA on reasoning benchmarks. Chain-of-thought and tool-use dramatically improve accuracy. Agents now handle multi-step real-world tasks."},
        ],
        "quantum": [
            {"title": "Quantum Computing 101", "url": "https://quantum.ibm.com", "snippet": "Quantum computers use qubits with superposition and entanglement. IBM Heron processor: 133 qubits. Google claims quantum supremacy on specific tasks."},
            {"title": "Quantum vs Classical", "url": "https://nature.com/quantum", "snippet": "Quantum excels at: cryptography, drug simulation, optimization. Estimated quantum advantage for general computing still 10+ years away."},
        ],
        "stock": [
            {"title": "S&P 500 Update", "url": "https://finance.yahoo.com", "snippet": "S&P 500 up 18% YTD. Tech leads gains. Fed signals two rate cuts in 2025. Inflation trending toward 2% target."},
        ],
        "climate": [
            {"title": "IPCC Report 2024", "url": "https://ipcc.ch", "snippet": "Global temps +1.1°C above pre-industrial. Renewables grew 50% in 2023. Carbon capture scaling. Net-zero by 2050 still achievable with strong policy action."},
        ],
    }

    results = []
    ql = query.lower()
    for key, items in db.items():
        if key in ql:
            results = items[:num_results]
            break

    if not results:
        results = [{
            "title": f"Results for: {query}",
            "url": f"https://search.example.com/?q={query.replace(' ', '+')}",
            "snippet": (
                f"{query} is an active field with significant recent developments. "
                "Multiple research groups report progress. Key findings suggest strong "
                "growth potential and ongoing innovation."
            ),
        }]

    return {"query": query, "results": results[:num_results]}


def _calculator(expression: str) -> dict:
    safe = {
        "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "pi": math.pi, "e": math.e, "abs": abs, "round": round, "pow": pow,
    }
    try:
        result = eval(expression, {"__builtins__": {}}, safe)  # noqa: S307
        formatted = f"{result:,.4f}" if isinstance(result, float) else str(result)
        return {"expression": expression, "result": result, "formatted": formatted}
    except Exception as exc:
        return {"expression": expression, "error": str(exc)}


def _sentiment_analysis(text: str) -> dict:
    positive = {"good","great","excellent","amazing","wonderful","fantastic","rose",
                "gain","up","growth","improved","positive","strong","success",
                "profit","increase","best","happy","love","bullish","surge"}
    negative = {"bad","terrible","awful","horrible","poor","fell","drop","down",
                "decline","loss","negative","weak","failure","decrease","worst",
                "sad","hate","crash","recession","bearish","plunge","fear"}
    tokens = [w.strip(".,!?") for w in text.lower().split()]
    pos = sum(1 for w in tokens if w in positive)
    neg = sum(1 for w in tokens if w in negative)
    total = pos + neg
    if total == 0:
        label, score = "neutral", 0.0
    else:
        score = round((pos - neg) / total, 3)
        label = "positive" if score > 0.2 else "negative" if score < -0.2 else "neutral"
    return {
        "text": text[:200],
        "sentiment": label,
        "score": score,
        "positive_signals": pos,
        "negative_signals": neg,
        "confidence": round(abs(score), 3),
    }


def _get_current_info(info_type: str, target: str = "") -> dict:
    if info_type == "datetime":
        now = datetime.datetime.now()
        return {
            "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "date": now.strftime("%B %d, %Y"),
            "time": now.strftime("%H:%M"),
            "day": now.strftime("%A"),
        }
    if info_type == "weather":
        city = target or "Unknown City"
        temp_c = random.randint(5, 38)
        cond = random.choice(["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Clear Skies"])
        return {
            "city": city,
            "temperature_celsius": temp_c,
            "temperature_fahrenheit": round(temp_c * 9 / 5 + 32, 1),
            "condition": cond,
            "humidity": f"{random.randint(35, 90)}%",
            "wind_speed": f"{random.randint(5, 35)} km/h",
            "note": "Simulated — swap with OpenWeatherMap free API",
        }
    if info_type == "stock":
        ticker = (target or "AAPL").upper()
        price = round(random.uniform(50, 500), 2)
        change = round(random.uniform(-5, 5), 2)
        return {
            "ticker": ticker,
            "price": f"${price}",
            "change_pct": f"{'+' if change >= 0 else ''}{change}%",
            "volume": f"{random.randint(1, 60)}M shares",
            "note": "Simulated — swap with Alpha Vantage free API",
        }
    return {"error": f"Unknown info_type: {info_type}"}


def _format_data(title: str, data: dict) -> str:
    lines = [f"## {title}", ""]
    for k, v in data.items():
        lines.append(f"**{k}:** {v}")
    return "\n".join(lines)


# ── Dispatcher ────────────────────────────────────────────────────────────────
def execute_tool(name: str, inputs: dict):
    dispatch = {
        "web_search":         _web_search,
        "calculator":         _calculator,
        "sentiment_analysis": _sentiment_analysis,
        "get_current_info":   _get_current_info,
        "format_data":        _format_data,
    }
    fn = dispatch.get(name)
    if fn:
        return fn(**inputs)
    return {"error": f"Unknown tool: {name}"}
