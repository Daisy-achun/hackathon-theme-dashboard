# HackMIT 2026 public gallery ingestion

Final normalized data: `app/data/works/hm26.json` (299 records).

Official source: https://plume.hackmit.org/api/v3/projects/gallery?hackathon_id=hack-2026&page=1

Pages 1–12 each contain 24 projects, page 13 contains 11, and page 14 is empty. Every page reports `total_projects=299`. Every record has `hackathon_id=hack-2026`. There are 299 unique IDs and zero duplicates or cross-event records. This is the complete **current public gallery** snapshot, not proof of coverage of private/deleted/historical submissions. The cached third-party ranking site reports 301; no undocumented records were added to close that discrepancy.

Raw page JSON files preserve full official project metadata and preferences. `hm2026_pages.json` concatenates the raw projects. `hm_audit.json` records counts, page/source hashes, confidence distribution and limitations. `hm_provenance.json` maps normalized IDs to raw source pages. `hm_classification.json` retains classification evidence, confidence, and cross-domain decisions. Frozen input batches plus `hm_label_review.py` reproduce the explicit semantic topic assignments without sponsor/track classification rules.

Classification: 199 high, 88 mid, 12 low. Twelve projects lack substantive write-ups, so their taxonomy slots are provisional and should be excluded from confident topic statistics. All categories come from `app/data/topics.json`. Topic labels represent the primary user purpose, not technologies mentioned or sponsor challenges. `tracks` preserves the official preferences array, including both judging tracks and sponsor challenges.

Description normalization preserves description plus functionality, without length truncation; missing text stays empty rather than fabricated. 32 projects have no official image key, so cover is empty. Other cover URLs are derived from the official image endpoint; images were not individually downloaded/verified.

`/tmp/plume-full.js` was an incomplete bundle at inspection (ended mid-expression); gallery API discovery and live successful responses supplied the authoritative evidence. This bundle is not treated as a complete cached frontend.

To refetch: `python3 analysis/axhm2026/hm_fetch.py` (all pages), or pass page numbers. Fetches use compression, 120-second timeout, unique temporary files and JSON validation before atomic replacement, preserving valid cached pages on failed downloads. Fetch history is append-only. To rebuild: run `hm_label_review.py`, then `hm_normalize.py`. Do not rerun normalization against a changed gallery count without reviewing its assertions and completing semantic labeling for new IDs.

No registry or bundle files were edited by this ingestion.
