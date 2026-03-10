from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import re

app = Flask(__name__)
CORS(app)

# ─── Groq Configuration ───────────────────────────────────────────────────────
GROQ_API_KEY = "your_groq_api_key_here"   # Replace with your key from https://console.groq.com
GROQ_MODEL   = "llama-3.3-70b-versatile"
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"


def call_groq(prompt: str) -> str:
    """Send a prompt to Groq and return the cleaned text response."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROQ_API_KEY}",
    }
    body = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
    }
    try:
        response = requests.post(GROQ_URL, json=body, headers=headers, timeout=30)
        response.raise_for_status()
        data   = response.json()
        result = data["choices"][0]["message"]["content"]
        # Strip stray markdown asterisks / underscores
        result = re.sub(r"[\*\_]{1,2}", "", result)
        return result.strip()
    except requests.exceptions.HTTPError as e:
        return f"API error {response.status_code}: {response.text}"
    except Exception:
        return "API error. Please check your API key and try again."


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate_campaign", methods=["POST"])
def generate_campaign():
    product  = request.form.get("product", "").strip()
    audience = request.form.get("audience", "").strip()
    platform = request.form.get("platform", "").strip()

    if not product or not audience or not platform:
        return jsonify({"result": "Error: Please provide product, audience, and platform."}), 400

    prompt = f"""You are an expert marketing strategist. Create a comprehensive marketing campaign strategy.

Product: {product}
Target Audience: {audience}
Platform: {platform}

Please provide:

CAMPAIGN OBJECTIVES
- State 2-3 clear, measurable campaign objectives

CONTENT IDEAS (5 ideas)
1. [Idea title]: [Brief description and execution tip]
2. [Idea title]: [Brief description and execution tip]
3. [Idea title]: [Brief description and execution tip]
4. [Idea title]: [Brief description and execution tip]
5. [Idea title]: [Brief description and execution tip]

AD COPY VARIATIONS (3 variations)
Variation 1 - Problem-Agitate-Solve (PAS):
[Write the ad copy]

Variation 2 - Social Proof:
[Write the ad copy]

Variation 3 - Limited-Time Offer:
[Write the ad copy]

CALL-TO-ACTION SUGGESTIONS
1. [CTA]: [Why it works for this audience]
2. [CTA]: [Why it works for this audience]
3. [CTA]: [Why it works for this audience]

TRACKING & MEASUREMENT
- List 3-4 key metrics to monitor

Keep the tone professional yet engaging. Be specific and actionable."""

    result = call_groq(prompt)
    return jsonify({"result": result})


@app.route("/generate_pitch", methods=["POST"])
def generate_pitch():
    product  = request.form.get("product", "").strip()
    customer = request.form.get("customer", "").strip()

    if not product or not customer:
        return jsonify({"result": "Error: Please provide product and customer persona."}), 400

    prompt = f"""You are an expert B2B sales coach. Create a personalized, compelling sales pitch.

Product/Solution: {product}
Customer Persona: {customer}

Please provide:

30-SECOND ELEVATOR PITCH
[Write a concise, punchy elevator pitch (max 80 words) that immediately grabs attention and communicates core value]

VALUE PROPOSITION
[Write a clear 2-3 sentence value proposition statement highlighting measurable business benefits]

KEY DIFFERENTIATORS
1. [Differentiator]: [Why it matters to this customer]
2. [Differentiator]: [Why it matters to this customer]
3. [Differentiator]: [Why it matters to this customer]
4. [Differentiator]: [Why it matters to this customer]
5. [Differentiator]: [Why it matters to this customer]

CALL-TO-ACTION
[Write a specific, low-friction CTA to move the prospect to the next stage — demo, trial, or meeting]

OBJECTION HANDLING
Common objection 1: [objection] → [response]
Common objection 2: [objection] → [response]

Make the pitch confident, customer-centric, and tailored to the stated persona's pain points."""

    result = call_groq(prompt)
    return jsonify({"result": result})


@app.route("/lead_score", methods=["POST"])
def lead_score():
    name    = request.form.get("name", "").strip()
    budget  = request.form.get("budget", "").strip()
    need    = request.form.get("need", "").strip()
    urgency = request.form.get("urgency", "").strip()

    if not name or not budget or not need or not urgency:
        return jsonify({"result": "Error: Please fill in all lead fields."}), 400

    prompt = f"""You are an expert sales qualification analyst. Score this lead using the BANT framework.

Lead Name: {name}
Budget: {budget}
Business Need: {need}
Urgency: {urgency}

Evaluate across four dimensions (score each out of 25):

SCORING BREAKDOWN
- Budget (0-25):  [score] — [1-sentence reasoning]
- Need   (0-25):  [score] — [1-sentence reasoning]
- Urgency (0-25): [score] — [1-sentence reasoning]
- Authority (0-25): [score] — [infer from context and explain]

LEAD QUALIFICATION SCORE: [total]/100

LEAD CATEGORY
[ ] HOT (90-100) — Immediate follow-up required
[ ] WARM (75-89) — Priority follow-up within 24 hours
[ ] LUKEWARM (60-74) — Nurture and follow up within a week
[ ] COLD (below 60) — Defer or disqualify

PROBABILITY OF CONVERSION: [X]%

DETAILED REASONING
[2-3 paragraphs explaining the score, what makes this lead strong or weak, and what factors could improve conversion]

RECOMMENDED NEXT ACTIONS
1. [Action]
2. [Action]
3. [Action]

Be analytical, specific, and use the provided data to justify every score."""

    result = call_groq(prompt)
    return jsonify({"result": result})


# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True)
