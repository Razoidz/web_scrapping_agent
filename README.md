---
title: AI News Comparison Agent
emoji: 📰
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# AI News Comparison Agent

A rule-driven AI agent in pure Python (Google Gemini API) that scrapes front-page
headlines from Punch, Vanguard and Premium Times and compares them.

- API docs: `/docs`
- Endpoint: `POST /compare` (cached for 10 minutes; `?refresh=true` forces a new run)
- Note: free Spaces sleep when idle, so the first request after a pause can take 30-60 s.
- Code: https://github.com/razoidz/<your-repo-name>
