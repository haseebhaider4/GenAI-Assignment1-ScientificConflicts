# Assignment 1: Detecting Scientific Conflicts with Prompting

Engineering with Generative AI, Winter Semester 2026/27. Syed Haseeb Haider Bukhari.

An LLM gets the abstracts of two papers that disagree and has to return the conflicting claim, the
conflict type and a short explanation as JSON. Three prompting strategies are compared against my own
gold labels.

## Paper pairs

| Pair | Paper A | Paper B | Gold conflict type |
|---|---|---|---|
| 1 | He et al. (2017), *Neural Collaborative Filtering* | Rendle et al. (2020), *Neural Collaborative Filtering vs. Matrix Factorization Revisited* | replication_failure |
| 2 | Ioffe & Szegedy (2015), *Batch Normalization* | Santurkar et al. (2018), *How Does Batch Normalization Help Optimization?* | contradictory_results |
| 3 | Gautret et al. (2020), hydroxychloroquine + azithromycin, open-label non-randomized trial (medRxiv) | RECOVERY Collaborative Group (2020), *Effect of Hydroxychloroquine in Hospitalized Patients with Covid-19* (NEJM) | methodological_disagreement |

## Repository layout

```
data/pairs.json          paper IDs used to fetch the abstracts
data/abstracts/          the exact text given to the model (one file per paper)
gold/                    gold-label JSON, one file per pair
src/fetch_abstracts.py   downloads the abstracts from arXiv, medRxiv and Europe PMC
src/prompts.py           the three prompting strategies
src/run_prompts.py       runs every strategy on every pair through the Groq API
src/evaluate.py          compares outputs with the gold labels, writes the results table
outputs/<model>/<strategy>/<pair>.json   model outputs
results/manual_scores.csv                my manual claim and explanation scores
results/results_table.md                 the comparison table used in the report
report/report.docx                       the two-page report
```

## How to run

Requires Python 3.10+ and a free Groq API key (https://console.groq.com).

```bash
pip install -r requirements.txt
cp .env.example .env          # then put your GROQ_API_KEY in .env

python src/fetch_abstracts.py # optional: abstracts are already in data/abstracts/
python src/run_prompts.py     # writes outputs/openai_gpt-oss-20b/<strategy>/<pair>.json
python src/evaluate.py        # writes results/results.csv and results/results_table.md
```

Options: `python src/run_prompts.py --strategy zero_shot` runs one strategy, and
`--model llama-3.3-70b-versatile` tries another Groq model.

Without a local Python install, the same commands run in Docker:

```bash
docker run --rm --env-file .env -v "$PWD:/app" -w /app python:3.12-slim \
  sh -c "pip install -q -r requirements.txt && python src/run_prompts.py && python src/evaluate.py"
```

The model is called with `temperature=0` and `seed=42`, so reruns should give the same or very similar
outputs. Groq does not guarantee fully deterministic results, so small wording changes are possible.

## Full-text PDFs (for Assignment 2)

The PDFs are not committed (`data/papers/` is git-ignored; the medRxiv preprint does not allow
redistribution). Download them here:

- Pair 1: https://arxiv.org/pdf/1708.05031 and https://arxiv.org/pdf/2005.09683
- Pair 2: https://arxiv.org/pdf/1502.03167 and https://arxiv.org/pdf/1805.11604
- Pair 3: https://www.medrxiv.org/content/10.1101/2020.03.16.20037135v1.full.pdf and
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7556338/
