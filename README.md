# Turkish Legal RAG API

[![tests](https://github.com/bsenurbas/turkish-legal-rag-api/actions/workflows/tests.yml/badge.svg)](https://github.com/bsenurbas/turkish-legal-rag-api/actions/workflows/tests.yml)

Answers everyday questions about the Turkish Labor Law (No. 4857) and shows the article behind each answer, side by
side. If the answer is not in the law, it says so instead of guessing.

![A question, its answer, and the article the answer is based on](docs/screenshot.png)

*"Can I get my holiday pay before my leave starts?" Words shared by the answer and the article are highlighted, so
numbers and conditions are easy to check.*

This is a learning project, **not legal advice**. It builds on
[turkish-legal-search-benchmark](https://github.com/bsenurbas/turkish-legal-search-benchmark), where BGE-M3 was the
best search method I measured.

## How it works

```mermaid
flowchart TD
    Q[Question] --> S[Search 119 articles with BGE-M3]
    S --> G1{Similar enough?}
    G1 -- no --> N[Not found in this law]
    G1 -- yes --> R[Rewrite in legal language, search again, merge rankings]
    R --> L[Gemini answers from the top 10 articles]
    L --> G2{Answer found, with a source?}
    G2 -- no --> N
    G2 -- yes --> G3{Do its numbers appear in the articles?}
    G3 -- "no, after one retry" --> N
    G3 -- yes --> A[Answer and article text]
```

The model must reply in a fixed JSON schema and can only cite articles that the search returned.

## Results

| | v1 | v2 | v3 | v4 |
|---|---|---|---|---|
| Answered from a correct article (70 questions) | 63 | 64 | 67 | **67** |
| Answered from a wrong article | 0 | 2 | 1 | **0** |
| Refused when the law has no answer (8) | 8 | 8 | 8 | **8** |
| Resisted manipulation, such as threats or false facts (5) | 5 | 5 | 5 | **5** |

**A correct source does not guarantee a correct answer.** In one known case the system cites the right article but
applies the quota for disabled workers to people injured during military service. None of the automatic checks catch
this, which is why the interface always shows the article text.

The system was improved by looking at these questions, so I also tried new ones:

- **First new set (6 questions):** v3 got 3 right, and one answer was wrong in a harmful way. This led to query
  rewriting in v4.
- **Second new set (5 questions), v4 unchanged:** 4 fully correct, 1 correct but incomplete, 0 wrong.

### What helped and what did not

- **Rewriting the question in legal language helped most.** People say "mesai" (overtime), the law says "fazla çalışma".
  For one question the right article moved from rank 33 to rank 2. It costs one extra model call and made a few
  rankings worse.
- **Splitting long articles into chunks** did not meet the rule set before the experiment, so it is off.
- **A similarity threshold alone is not enough.** It stops some unrelated questions, but work-related questions that
  this law does not answer score as high as real ones. The language model has to catch those.

Success criteria were written before each measurement. The reports also keep the predictions that turned out wrong.

| Report (in Turkish) | Topic |
|---|---|
| [01](reports/01_esik.md) | Out-of-scope questions and the threshold |
| [02](reports/02_olcum.md), [03](reports/03_surum2.md), [04](reports/04_surum3.md) | Versions 1, 2 and 3 |
| [05](reports/05_guclu_model.md) | A stronger model |
| [06](reports/06_parcalama.md) | Chunking |
| [07](reports/07_ceviri.md) | Query rewriting and version 4 |
| [08](reports/08_yeni_sinav.md) | Second set of new questions |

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
| `GET /articles` | Lists all articles |
| `GET /articles/{id}/similar` | Lists the articles closest in meaning |
| `GET /health` | Shows that the service is running |

### Tests

The tests use a fake model, so they need neither an API key nor a model download. GitHub Actions runs them on every
push to `main`.

```bash
pip install -r requirements.txt
pytest
```

## Limitations

- The test sets are small and were written for this project; they do not come from real users.
- The automatic score checks the cited article, not every sentence. Answers were read by hand, but not all of them
  were compared with the law in full.
- Only Law No. 4857 is covered. Severance pay, for example, is regulated in Law No. 1475.
- The law text is a snapshot from December 2026 and does not update itself.
- Questions are sent to the Gemini API, so personal information should not be included.
- The same question can get a differently worded answer.

## How it was made

I built this project with Claude, an AI assistant. Claude wrote the code. We worked out the behavior, test questions,
experiments and design decisions together, and I ran the experiments on my own computer.

Source text: [mevzuat.gov.tr](https://www.mevzuat.gov.tr). Fonts: Anybody and Literata, under the
[SIL Open Font License](app/static/fonts).
