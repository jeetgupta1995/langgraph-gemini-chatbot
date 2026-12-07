# LangGraph + Gemini Q&A Chatbot

Streamlit chatbot powered by Google Gemini and LangGraph.

## 1. Create a Gemini API key

1. Open https://aistudio.google.com/app/apikey
2. Sign in with your Google account.
3. Create an API key in Google AI Studio.
4. Keep it private. Do not commit it to GitHub.

Google's Gemini API has a free tier for selected models and regions, with rate limits and quotas. Availability can change. Check https://ai.google.dev/gemini-api/docs/pricing and https://ai.google.dev/gemini-api/docs/rate-limits.

## 2. Run locally (macOS)

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `GOOGLE_API_KEY` to your own key.

```bash
streamlit run app.py
```

Open http://localhost:8501.

## 3. Push to GitHub

```bash
git init
git add .
git status
git commit -m "Initial LangGraph Gemini chatbot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/langgraph-gemini-chatbot.git
git push -u origin main
```

Verify `.env` is not included. Only `.env.example` should be committed.

## 4. Deploy on Render

1. Push the project to GitHub.
2. In Render, choose New + > Blueprint and connect this repository, or create a Web Service manually.
3. Render detects `render.yaml`.
4. In Render Environment settings, add `GOOGLE_API_KEY` with your secret.
5. Deploy.

Manual settings:
- Build: `pip install -r requirements.txt`
- Start: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## 5. Important notes

- This version uses Gemini, not OpenAI. It still uses LangGraph for orchestration.
- The free tier is not unlimited. Model availability, daily request limits and quotas depend on Google's current policy, account and region.
- Gemini free-tier data handling may differ from paid tier. Do not send confidential or personal data unless you have reviewed Google's current terms and data-use policy.
- In-memory LangGraph conversation state resets when the process restarts. Add a persistent checkpointer/database before production.
- Render's free web service may spin down after inactivity.
