import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import anthropic

app = Flask(__name__)
CORS(app)

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyse", methods=["POST"])
def analyse():
    data = request.json

    player = data.get("player", "Player")
    opponent = data.get("opponent", "Opponent")
    scores = data.get("scores", [])
    shots = data.get("shots", {})
    rallies = data.get("rallies", {})

    shot_summary = "\n".join([
        f"{s['label']}: {s['total']} shots, {s['won']} won, {s['lost']} lost ({round(s['won']/s['total']*100) if s['total'] > 0 else 0}% effectiveness)"
        for s in shots.values()
    ])

    score_summary = ", ".join([f"Game {i+1}: {g[0]}-{g[1]}" for i, g in enumerate(scores)])

    prompt = f"""You are an expert badminton performance coach. Analyse this match data and give a practical, personalised coaching report.

Player: {player} vs {opponent}
Scores: {score_summary}

Shot data:
{shot_summary}

Rally stats:
- Total rallies: {rallies.get('total', 0)}
- Average rally length: {rallies.get('avglen', 0)} shots
- Longest rally: {rallies.get('longest', 0)} shots
- Unforced errors: {rallies.get('errors', 0)}
- Service faults: {rallies.get('sfaults', 0)}
- Net faults: {rallies.get('nfaults', 0)}

Please give:
1. Overall match assessment (2-3 sentences)
2. Top 3 strengths from this match
3. Top 3 areas to improve
4. 2 specific drills based on the weaknesses
5. Tactical advice for the next match

Keep it direct, practical and specific to the numbers. Plain English, no jargon. Do not use markdown symbols like # or ##. Use plain text headings only."""
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    return jsonify({"analysis": message.content[0].text})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
