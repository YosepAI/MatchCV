# MatchCV

**Your next opportunity starts with better preparation.**

MatchCV helps job seekers (students, young graduates, career changers) prepare for a specific job offer. Upload your CV and the offer, and MatchCV gives you:

- a **compatibility score** built only from evidence found in your CV (no gut-feeling grade);
- the **evidence** behind each requirement of the offer: met, partly met, or missing;
- **targeted interview questions** on your gaps and strengths, to practise before the real interview;
- an **ATS check**: what may block your CV in recruiters' screening software;
- a **reorganised version of your CV** for this offer (Word download), with nothing invented.

## How it works

```
CV + offer (.txt / .pdf)
 → extraction.py      read the text
 → anonymisation.py   remove name, email, phone, address, age, gender, nationality… (locally)
 → organisation.py    turn the CV into a structured model (LLM)
 → schema.py          check that structure (pydantic)
 → match.py           compare CV and offer, quote evidence word for word (LLM)
 → verify.py          reject any quote that is not really in the CV (local)
 → baseline.py        compute the score from verified evidence only
 → question.py        interview questions (LLM)
 → ats.py             ATS obstacles (local)
 → reorganisation.py  reorganised CV, .docx (local, no new text)
```

Design choices:
- **Privacy**: personal data is removed on your computer before anything is sent to the language model.
- **Faithfulness**: the score uses only quotes that `verify.py` found in the CV, so the model cannot invent skills.
- **Honest advice**: the ATS check never tells you to add a keyword you cannot back up.

## Built with AI

MatchCV was designed and coded step by step with an AI coding assistant (Claude Code), and it uses the Claude API (Anthropic) for the three language steps (organisation, matching, questions). Everything else (anonymisation, verification, score, ATS check, reorganisation) runs locally in plain Python.

## Run it

Requirements: Python 3.11+ and an Anthropic API key.

```bash
git clone <this repository>
cd <repository folder>
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your-key" > .env
streamlit run app.py           # website, http://localhost:8501
# or, in the terminal:
python main.py exemples/cv_ingenieur_mecanique.txt exemples/offre_ingenieur_mecanique_aero.txt
```

The `exemples/` folder holds **fictional** CVs and job offers for testing.

## Project structure

| Path | Role |
|---|---|
| `app.py` | Website entry point (Streamlit) |
| `pages_site/` | Website pages (home, analysis, ATS check, interview preparation…) |
| `pipeline.py`, `main.py` | Full analysis, from the site or the terminal |
| `comptes.py` | Local accounts and saved analyses (`data/`, not published) |
| `style.py`, `resultats.py` | Look and display of results |
| `exemples/` | Fictional test CVs and offers |
