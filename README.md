# Multi-Agent Research Analyst

A Streamlit app that takes a research topic, gathers information from the web, writes a report and reviews it.

**Live demo:** https://research-analyst.streamlit.app/

![App screenshot](assets/screenshot.png)

## The problem
Researching a topic means searching, reading several pages and organising notes. This project automates that workflow. Always verify important facts in the report.

## How it works

```mermaid
flowchart LR
    A[Your topic] --> B[Search agent]
    B --> C[Reader agent]
    C --> D[Writer chain]
    D --> E[Critic chain]
    E --> F[Report and feedback]
```

| Step | Job |
|---|---|
| Search agent | Finds relevant web sources using Tavily |
| Reader agent | Scrapes a page for more detail |
| Writer chain | Turns the findings into a report |
| Critic chain | Reviews the report and gives feedback |

## Tech stack
Python, Streamlit, LangChain, Google Gemini, Tavily, BeautifulSoup

## Project structure
```text
app.py         Streamlit interface
pipeline.py    Runs the research steps in order
agents.py      Agents and writer/critic chains
tools.py       Web search and page scraping
```

## Run locally
```bash
git clone https://github.com/YOUR-USERNAME/research-analyst.git
cd research-analyst
pip install -r requirements.txt
```

Create a `.env` file:
```text
GOOGLE_API_KEY=your_key
TAVILY_API_KEY=your_key
```

Then run `streamlit run app.py`.

## Limitations
- Reports can contain mistakes.
- Some websites cannot be scraped.
- Results depend on API availability and usage limits.

## What I plan to improve
- Show sources beside claims.
- Let the writer revise using the critic's feedback.
