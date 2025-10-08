# AI Trends Summarizer

End-to-end pipeline that fetches **live AI content** (RSS + Hacker News), scores what’s **trending**, and generates a **summarized daily report** in Markdown.

## Features
- Pulls from curated RSS feeds (OpenAI, Google AI, DeepMind, HF, arXiv, etc.).
- Pulls Hacker News stories using Algolia API (no key needed).
- Deduplicates, normalizes, and assigns a **Trending Score** combining recency, source weight, and HN points.
- Summarizes each item with TextRank (via `sumy`) for extractive summaries (no paid LLM required).
- Outputs a daily report to `reports/YYYY-MM-DD.md` + a compact JSON.
- GitHub Actions workflow included to **run on a schedule** and **commit reports**.

## Quickstart (Local)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m nltk.downloader punkt
python main.py --days 2 --max-items 30
```

The report will be saved under `reports/2025-10-08.md`.

## Configure Sources
Edit `config/sources.yaml` to add/remove feeds, or tune Hacker News query.

## GitHub Actions (Automated)
1. Create a new GitHub repo and push this folder.
2. Ensure Actions are enabled and default permissions allow `contents: write`.
3. The workflow runs **daily at 07:00 UTC** and on manual dispatch. It commits new reports.

## Optional: LLM Summaries
This project uses extractive summaries by default. If you want **abstractive** (LLM) summaries:
- Add your provider of choice in `src/summarize.py` (OpenAI, Anthropic, etc.).
- Set your API key via GitHub repo secrets and update the workflow.

## CLI
```bash
python main.py --days 1 --max-items 40 --min-score 0
```
- `--days`: how many days back to consider for recency scoring (default 2)
- `--max-items`: cap items before summarization (default 50)
- `--min-score`: filter by trending score floor (default 0)
- `--output-dir`: where to write reports (default `reports/`)
```

## Output
- `reports/YYYY-MM-DD.md` → human-friendly digest
- `reports/YYYY-MM-DD.json` → structured data (title, url, source, score, summary, tags)

---

**Note:** The included GitHub Action executes in GitHub's environment (with live internet). Running locally requires an internet connection.
