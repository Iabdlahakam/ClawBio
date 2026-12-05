# Saved source excerpts

The repository is MIT-licensed; the papers are not. These files therefore hold **only the sentences that back a curated value**
in `../variants.json`, not the papers or their abstracts. Each carries the DOI, PMC or PubMed id, retrieval date and licence
line as attributes, and the `citation` it came from. Their SHA-256 is pinned in `../variants.json`; the skill refuses a file that
differs. The hash of the upstream text each was cut from is kept as `upstream_sha256` (a hash, not the text), so `--verify-live`
can report when a source has changed.

| File | Work | Retrieved | Licence |
|---|---|---|---|
| `nature2026_PMC13190316_excerpt.xml` | Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature (2026). doi:10.1038/s41586-026-10330-z. PMC13190316 | 2026-12-05 from Europe PMC (`/PMC13190316/fullTextXML`) | CC BY-NC-ND 4.0, as stated in the PMC record. Redistributed here only as short attributed quotations; no adaptation. |
| `dawed2023_pubmed_36528349_excerpt.xml` | Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0. PMID 36528349 | 2026-12-05 from NCBI efetch (PubMed abstract) | Not verified here: Europe PMC lists CC BY for this record, but the abstract is the publisher's. Treated as non-permissive and excerpted. |

To check a value against the whole paper, open the DOI. `--verify-live` does this automatically: it re-fetches the full text and
re-resolves every quote against it.

What was not read: the Nature supplementary tables and extended-data files (HTTP 403 on retrieval), and the full text of Dawed 2023
(no open full text was reachable). Where the main text or abstract prints no CI or n, the curation holds `null`.
