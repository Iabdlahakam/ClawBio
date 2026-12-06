# Search record: MODY probability calculator coefficients (2026-12-06)

Target: the intercept and coefficients of Shields et al., Diabetologia 2012;55:1265-1272 (doi 10.1007/s00125-011-2418-8), the model behind the online calculator at diabetesgenes.org.

1. Web search 1 (Shields 2012 coefficients, open access): found the paper in PubMed Central (PMC3328676) and White Rose (eprints.whiterose.ac.uk/101354). Results showed the abstract only; no coefficients.
2. Web search 2 (intercept, coefficients, supplementary): one result described Table 1 as holding "characteristics and associated beta-coefficients and ORs"; the table contents were not returned. A 2024 paediatric model (doi 10.1038/s41598-024-60160-0) is a different model.
3. Fetch of https://pmc.ncbi.nlm.nih.gov/articles/PMC3328676: blocked by a browser-check page (176 characters, no article text). Not retried.

Outcome: NOT VERIFIED. Table 1 may print usable coefficients in an open-access article, but no coefficient was read from any source, so none is used. Nothing was taken from memory. To close this: read Table 1 and the supplement in a browser, check the licence, then curate the values with a verbatim quote like the other sources.

## Update 2026-12-06 (later): the paper was read

The open-access PDF from White Rose (https://eprints.whiterose.ac.uk/id/eprint/101354/2/MODY.pdf, CC BY-NC) was downloaded and its text extracted with `pdftotext`. Findings:

- Table 1 prints the beta coefficients (with SE, z, p, OR, 95% CI) for both models. Curated in `curation/shields2012.json` with verbatim quotes.
- Table 2 prints sensitivity, specificity, LR+ and PPV per cut-off. Curated.
- The Discussion gives the testing thresholds (>25% not insulin-treated, >10% insulin-treated) and states the dataset was solely white Europeans. Curated.
- The INTERCEPT is not printed: 0 matches for "intercept" and "constant" in the extracted text. The ESM supplement was not read. The probability therefore cannot be computed exactly; none is derived or assumed.

This supersedes the earlier outcome "NOT VERIFIED" for the coefficients and cut-offs. The calculator itself stays not computable from open sources.
