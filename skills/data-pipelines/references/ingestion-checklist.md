# Document Parsing, Chunking & Sync Checklist

## Intermediate Format Selection
| Input Type | Recommended Strategy | Trap to Avoid |
| :--- | :--- | :--- |
| Multi-column PDFs / Tables / Formulas | Layout-aware parser (e.g., Docling `DoclingDocument` -> Markdown/JSON) | Naive `pdftotext` interleaving two columns into nonsense sentences |
| Scanned PDFs / Images | OCR / VLM pass routed to GPU worker queue | Running OCR blindly on native digital PDFs (slow + introduces typos) |
| Markdown / Docs | Header-aware AST splitter keeping heading breadcrumb prefix | Splitting inside fenced code blocks |
| HTML / Web | Main-content extraction stripping nav, footer, cookie banners | Embedding repeated sidebar links across every chunk |

## Required Chunk Metadata Envelope
- `doc_id` — stable canonical ID from source system
- `chunk_id` — deterministic hash/UUID for idempotent upsert & diffing
- `content_hash` — SHA-256 of raw source bytes (skip unchanged re-embeds)
- `source_uri` — deep link for citation rendering
- `section_path` — breadcrumb list (e.g., `["Security", "Auth", "Tokens"]`)
- `updated_at` — ISO-8601 timestamp for freshness weighting & incremental sync
- `tenant_id` / `acl_groups` — mandatory authorization filter fields

## Operational Edge Cases
- **Docling MCP modes:** Prefer remote lightweight mode when client hosts lack GPU/OCR dependencies; reserve local mode for air-gapped or full-control environments.
- **Tombstone cleanup:** Compare latest manifest `doc_id` set per connector partition and purge stale chunks whose `content_hash` or `version` was superseded.
