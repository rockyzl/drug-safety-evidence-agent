# Drug-Safety Evidence Desk

**Could a research analyst have written this brief a year earlier?** I built a prototype that links each statement to a dated source and shows which sections still need evidence. Try the same request for a tofacitinib briefing at two different dates.

![At the end of 2020 no documents qualified. At the end of 2021 one FDA communication supported a partial brief with five statements.](docs/date-cutoffs.png)

| Source cutoff | What the analyst can take forward |
|---|---|
| [December 2020](reports/examples/no-evidence.json) | Leave the brief open. None of the four documents qualified, so the draft contained zero claims. |
| [December 2021](reports/examples/history-2021.json) | Review the regulatory section. Its five statements all cite **one FDA communication**. The research and label sections still need sources. |

This comparison covers only [four prepared documents](app/data/source-manifest.json). An empty result identifies a gap in this collection. It says nothing about what else existed on that date.

**[Try the recorded examples](https://drug-safety-evidence-agent-1038659864130.us-central1.run.app)** · [Trace a study finding and an FDA action to their sources](docs/worked-example.md) · [Inspect the saved citations](reports/examples/fda-warning.json)

Run `python docs/check_examples.py` to [verify the dates, source IDs and counts](docs/check_examples.py) offline. A reviewer still needs to read the cited text to decide whether it supports each statement.

## Open the saved result in the demo

1. Open the [Evidence Desk demo](https://drug-safety-evidence-agent-1038659864130.us-central1.run.app). Under **Explore six examples**, select **Did FDA remove the warning?**
2. In **Safety-team brief**, find **Cross-source interpretation**. Expand a citation to see the dated source, the cited excerpt where available, and a link to the original. **Questions for human review** shows what the draft leaves open.
3. Select **What was available in 2021?** to see a partial brief with just the indexed FDA communication. Select **What if no sources qualify?** to see the empty result at the end of 2020.

Selecting an example loads its original question, cutoff, and recorded model output without making a new model call. **Run agent** submits the current question and cutoff for a new model call against the same prepared collection.

## What the evidence covers

The tofacitinib collection contains two research abstracts, one FDA communication, and selected sections of one prescribing-information version. The cutoff filters those four documents by their recorded publication or version dates. Each run searches the same prepared snapshots. The draft and its automated checks are for research review only. [Source manifest](app/data/source-manifest.json)

### All saved examples

| Example | What to inspect |
|---|---|
| [Prepare a safety-team brief](reports/examples/safety-brief.json) | Research, FDA and label perspectives in one draft |
| [Why do the studies differ?](reports/examples/study-differences.json) | Study design, populations, and a drafted claim withheld by the checks |
| [Did FDA remove the warning?](reports/examples/fda-warning.json) | The distinction between a study finding and a regulatory action |
| [What does the label say?](reports/examples/label-review.json) | Cardiovascular warnings in the indexed label version |
| [What was available in 2021?](reports/examples/history-2021.json) | A partial brief based on the one eligible document |
| [What if no sources qualify?](reports/examples/no-evidence.json) | Zero eligible documents and zero claims |

Each saved answer has a timestamp and run ID. The manifest records which Vertex AI runs were reused or generated for the six examples. [Example manifest](reports/examples-manifest.json)

![Evidence Desk demo interface](docs/preview.png)

## Implementation

| Component | Implementation |
|---|---|
| Agent workflow | LangGraph, validated model-generated search plan, bounded read-only tool dispatch |
| Generation and verification | Vertex AI (`google/gemini-3.8-flash`) via its OpenAI-compatible API, with separate drafting and support-assessment calls |
| Retrieval | Chroma vectors with Vertex `text-embedding-005`, lexical token overlap, and reciprocal rank fusion |
| Evidence | FDA communication, selected DailyMed label sections, two PubMed abstracts |
| Provenance | Source URLs, publication/version dates, SHA-256 hashes, stable passage IDs |
| Checks | Reference membership, exact quote, date cutoff, model-assessed support |
| Web | FastAPI, server-sent events, responsive HTML/CSS/JS designed in Paper |
| Hosting | Google Cloud Run, dedicated service account, Google ADC authentication |
| AWS Bedrock | Converse adapter implemented and contract-tested; **not live-verified** |

No full source corpus or API key is committed. The ingestion script fetches the public source snapshots. Public manifests record what was used. Research papers are abstract-only; this is not a systematic review or comprehensive search service.

## Run locally

Requirements: Python 3.11+, [uv](https://docs.astral.sh/uv/), an authenticated `gcloud` CLI and a Google Cloud project with Vertex AI enabled and access to the configured models. The caller needs Vertex AI invocation permissions. The local launcher captures a short-lived access token without printing it; Cloud Run uses its service account through ADC.

```bash
uv sync --frozen
export GOOGLE_CLOUD_PROJECT=your-project-id
uv run python scripts/ingest.py
uv run python scripts/with_google_login.py scripts/index.py
uv run python scripts/with_google_login.py -m uvicorn app.main:app --host 127.0.0.1 --port 8186
```

Open http://127.0.0.1:8186. Ingestion uses cached documents unless called with `--refresh`. Indexing and live queries incur model/embedding API charges. When refreshing the corpus, also re-run indexing, evaluation and regenerate the saved example so their provenance remains aligned. The existing report describes the checked-in manifest hashes, not future snapshots.

```bash
uv run pytest -q
uv run python scripts/with_google_login.py scripts/vertex_smoke.py
uv run playwright install chromium
uv run python scripts/browser_smoke.py http://127.0.0.1:8186
```

The repository includes the recorded examples and evaluation files. After index preparation, the local app can display them. To regenerate missing examples, run `uv run python scripts/with_google_login.py scripts/generate_examples.py` with `GOOGLE_CLOUD_PROJECT` set.

Restart the local launcher if its short-lived token expires. To use Google ADC directly, export the configuration in `.env.example` with your project and run the Python entry points without the launcher. The application does not automatically load `.env` files.

An optional OpenAI generation/embedding provider remains supported; it requires an available API quota and the corresponding rebuilt index. Vertex and OpenAI use separate Chroma collections because their embedding spaces differ. The checked-in regression report records the earlier OpenAI configuration, not Vertex accuracy.

## Optional Bedrock generation

Configure AWS credentials using your normal local login/profile; do not paste keys into code. Set `EVIDENCE_PROVIDER=bedrock`, `BEDROCK_MODEL_ID` to an enabled model/inference profile, and `AWS_REGION`. The adapter uses [Bedrock Converse](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html). The role needs permission to invoke the selected model. Also configure `EMBEDDING_PROVIDER` and `EMBEDDING_MODEL` for either Vertex or OpenAI and build that index; there is no AWS embedding adapter. This adapter has a stubbed contract test, not a verified AWS deployment.

## Deployment

`scripts/deploy.sh` builds a private image and deploys Cloud Run using Vertex generation and embeddings. Set `CLOUD_PROJECT`; create an Artifact Registry repository `evidence-desk` and runtime service account `evidence-desk`, with `roles/aiplatform.user` on the project. Prepare the Vertex index and run the runtime smoke script before building. No model API key is embedded or mounted; the service uses ADC. The script removes the previous OpenAI key mount, uses one worker, at most one instance, and scales to zero.

Anonymous usage is limited to two active runs, 20 runs/hour and 80/day per process. Counters reset after restart; these are not guaranteed spending limits. Change `DAILY_RUN_LIMIT` for a smaller daily allowance. Public access is intentional for the portfolio demo.

## Engineering checks and limits

The historical **OpenAI** regression run completed 34/36 cases; 37 of 138 drafted claims were withheld and 6/6 out-of-scope prompts produced no published claims. Two provider failures remain in that report; a subsequent probe reported `credit_balance_exhausted`. The live service now uses **Vertex AI**, verified separately by the small runtime suite in [vertex-smoke.json](reports/vertex-smoke.json). The earlier regression scores do not transfer to the new model. These are engineering checks, **not clinical accuracy scores**. The same model family generates and verifies. [Full evaluation](docs/evaluation.md).

No patient information, internal pharmaceutical data, safety submissions or production pharmacovigilance integrations are used. Do not submit patient or confidential information. Each live run searches a **preloaded Chroma index**, not the live web. Date filtering excludes newer indexed versions; it does not reconstruct historical pages. Review original sources before using a result.

- [中文五分钟演示讲稿](docs/walkthrough.zh.md)
- [Architecture and interview explanation](docs/architecture.md)
- [Design tool research and Paper implementation](docs/design.md) · [Paper canvas](https://app.paper.design/file/01M7GZ4X3RT3H1KPN7BEJK659S)
- [Source manifest](app/data/source-manifest.json)
- [Case-level evaluation results](reports/evaluation.json)

Code is MIT licensed. IBM Plex fonts use the bundled SIL Open Font License. Third-party source documents retain their original terms and are fetched separately; the code license does not cover them.
