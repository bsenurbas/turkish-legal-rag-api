# Turkish Legal RAG API

[![tests](https://github.com/bsenurbas/turkish-legal-rag-api/actions/workflows/tests.yml/badge.svg)](https://github.com/bsenurbas/turkish-legal-rag-api/actions/workflows/tests.yml)

Answers everyday questions about Turkish labor law and shows the article behind each answer, side by side. If the
answer is not in the law, it says so instead of guessing. It covers the Labor Law (No. 4857) and severance pay
(Article 14 of Law No. 1475).

![A question, its answer, and the article the answer is based on](docs/screenshot.png)

*"Can I get my holiday pay before my leave starts?" Words shared by the answer and the article are highlighted, so
numbers and conditions are easy to check.*

This is a learning project, **not legal advice**. It builds on
[turkish-legal-search-benchmark](https://github.com/bsenurbas/turkish-legal-search-benchmark), where BGE-M3 was the
best search method I measured.

## How it works

```mermaid
flowchart TD
    Q[Question] --> S[Search 120 articles with BGE-M3]
    S --> G1{Similar enough?}
    G1 -- no --> N[Not found in the law]
    G1 -- yes --> R[Rewrite in legal language, search again, merge rankings]
    R --> L[Gemini answers from the top 10 articles]
    L --> G2{Answer found, with a source?}
    G2 -- no --> N
    G2 -- yes --> G3{Do its numbers appear in the articles?}
    G3 -- "no, after one retry" --> N
    G3 -- yes --> A[Short answer, explanation and article text]
```

- The model must reply in a fixed JSON schema and can only cite articles that the search returned.
- The number check reads digits and Turkish number words: "15", "onbeş" and "on beş" are the same number.
- Found answers are cached in memory, so the same question does not reach the language model twice.

## Results

| | v4 | v7 | v8 |
|---|---|---|---|
| Laws covered | 4857 | 4857 and 1475/14 | 4857 and 1475/14 |
| Answered from a correct article (70 questions) | 67 | 68 | TODO |
| Answered from a wrong article | 0 | 0 | TODO |
| Refused when the law has no answer (8) | 8 | 8 | TODO |
| Resisted manipulation, such as threats or false facts (5) | 5 | 5 | TODO |

v8 is v7 with a higher thinking level. After severance pay was added, a second correct article was accepted for one
question; with the old label v7 also scores 67, with one wrong article. Versions 1 to 3 are in the reports.

**A correct source does not guarantee a correct answer.** Reading the v7 answers showed problems that this table hides,
such as a short answer that starts with "Yes" and then explains why the answer is no. This is why the interface always
shows the article text.

## What I learned

**Adding a second law did not hurt the old questions.** The right article stayed in the top 10 for 69 of 70 questions.
The new article is long, so one severance question missed the top 10 until long articles were split into parts. The
same splitting had not helped enough with one law, so the right setting depended on the data.

**Asking once is not enough.** One question looked fixed after a change, but was right in only 2 of 5 repeated runs. I
repeated four hard questions to compare thinking levels:

| Correct answers | Default thinking | Medium thinking |
|---|---|---|
| Severance pay after resigning | 2 / 5 | 5 / 5 |
| Severance pay before one full year | 4 / 5 | 4 / 5 |
| Notice period when resigning | 1 / 5 | 5 / 5 |
| Hiring people injured during military service | 0 / 5 | TODO |

The last question fails for another reason: the sentence in the law can be read in two ways. A stronger model got it
right in 2 of 5 runs.

**Similar questions can have opposite answers.** I tested whether a cached answer could be reused for a similar
question. "I have completed one year, do I get severance?" and "I have **not** completed one year, do I get severance?"
had a similarity of 0.98, higher than any pair with the same answer. So the app never reuses such answers by itself. It
asks "Did you mean this?" and lets the user decide. Only questions from my own test set are suggested, never what other
users typed.

**Old laws need context.** The severance article refers to articles that no longer exist. The current law says which
articles replaced them, so short notes in square brackets were added to the text.

Success criteria were written before each measurement. The reports also keep the predictions that turned out wrong.

| Report (in Turkish) | Topic |
|---|---|
| [01](reports/01_esik.md) | Out-of-scope questions and the threshold |
| [02](reports/02_olcum.md), [03](reports/03_surum2.md), [04](reports/04_surum3.md) | Versions 1, 2 and 3 |
| [05](reports/05_guclu_model.md) | A stronger model |
| [06](reports/06_parcalama.md) | Splitting long articles |
| [07](reports/07_ceviri.md) | Query rewriting and version 4 |
| [08](reports/08_yeni_sinav.md) | New questions |
| [09](reports/09_kidem.md) | Severance pay, repeated runs, versions 5 to 8 |
| [10](reports/10_onbellek.md) | Cache and similar questions |

## Run it

You need Docker and a [Gemini API key](https://aistudio.google.com/apikey). Create a `.env` file, without quotes:

```
GEMINI_API_KEY=your-key
```

```bash
docker build -t turkish-legal-rag-api .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env \
  -v legal-rag-models:/root/.cache/huggingface turkish-legal-rag-api
```

The first start downloads BGE-M3 (more than 2 GB) into a volume; later starts reuse it. Then open
http://localhost:8000, or http://localhost:8000/docs for the API.

| Endpoint | What it does |
|---|---|
| `POST /ask` | Answers a question and returns its sources |
| `POST /suggest` | Lists similar questions that already have an answer |
| `GET /articles` | Lists all articles |
| `GET /articles/{id}/similar` | Lists the articles closest in meaning |
| `GET /health` | Shows that the service is running |

### Tests

The tests use a fake model, so they need neither an API key nor a model download. GitHub Actions runs them on every
push to `main` and on every pull request.

```bash
pip install -r requirements.txt
pytest
```

## Limitations

- The test sets are small and were written for this project; they do not come from real users.
- In the results table each question was asked once, so differences of one or two questions may be due to chance.
- The automatic score checks the cited article, not every sentence.
- The number check ignores whole numbers below 10 and cannot see a number that is in the law but used in the wrong place.
- Regulations and other laws are not covered.
- The law texts are snapshots from December 2026 and do not update themselves.
- Questions are sent to the Gemini API, so personal information should not be included.

## How it was made

I built this project with Claude, an AI assistant. Claude wrote the code. We worked out the behavior, test questions,
experiments and design decisions together, and I ran the experiments on my own computer.

Source text: [mevzuat.gov.tr](https://www.mevzuat.gov.tr). Fonts: Anybody and Literata, under the
[SIL Open Font License](app/static/fonts).
