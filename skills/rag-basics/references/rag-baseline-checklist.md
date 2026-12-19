# Baseline RAG Debugging & Contextual Header Checklist

## Diagnostic Matrix (Fix the Right Layer First)
| Symptom | Likely Root Cause | Where to Fix |
| :--- | :--- | :--- |
| Right doc never appears in `top_k` | Poor chunking, vocabulary mismatch (acronyms/IDs), stale index | `data-pipelines` / `retrieval-engineering` |
| Right doc appears at rank 12 (missed `top_k=5`) | No reranker / noisy embeddings | `retrieval-engineering` |
| Right chunk IS in `top_k`, answer ignores it | Poor context formatting, buried in middle, conflicting chunks | `context-engineering` / `prompt-engineering` |
| Answer sounds right but cites wrong/fake URL | Unvalidated LLM citation text | Enforce server-side citation ID lookup |
| Model guesses on missing facts | Weak abstention instruction / no relevance threshold | Grounding prompt + minimum score gate |

## Minimal Grounding Envelope
```xml
<sources>
  <source id="1" uri="https://internal.example/doc-a#limits">
    [Section: API Limits] Rate limit is 120 requests/minute per key.
  </source>
</sources>
```
- Always strip or escape stray closing `</source>` tags inside untrusted source text to prevent delimiter breakouts.
