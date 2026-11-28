---
title: "ESCAPE: Online-Offline PIR"
slug: escape-pir
type: deep-dive
pillars: ["cryptography"]
readiness: research
description: "ESCAPE is a single-server online-offline private information retrieval scheme that refreshes its hint on the fly instead of rebuilding it."
dek: "Single-server online-offline PIR that refreshes the hint on the fly instead of rebuilding it. IEEE S&P 2027 (minor revision). Implementation is a C prototype, not a production library."
updated: 2026-10-21
created: 2026-10-21
origin: vault
source: "13-Private-Information-Retrieval/ESCAPE.md"
aliases: ["ESCAPE PIR", "Efficient Single-Server Online-Offline PIR"]
tags: ["pir", "escape", "online-offline-pir", "single-server", "lhe", "ieee-sp", "virginia-tech", "bosch"]
related: ["pir-research-frontier", "simplepir-doublepir", "private-information-retrieval"]
---

## Summary

ESCAPE (ePrint [2026/2033](https://eprint.iacr.org/2026/2033), Hoang-Dung Nguyen, Jorge Guajardo, Thang Hoang) is a single-server online-offline PIR. The client keeps a query-independent hint. Each query is encrypted under lattice-based LWE; the server's answer is compressed with Paillier, so the response size stays constant while online work stays sublinear. The claim that distinguishes it from Piano-class online-offline PIR is that the consumed hint is refreshed on the fly. There is no periodic full rebuild.

ePrint publication info, as of the 2026-10-13 revision: **Published elsewhere. Minor revision. IEEE S&P 2027**. History on that page: received 2026-09-14; last of 3 revisions 2026-10-13. Contact addresses on the page are `nhd@vt.edu`, `jorge.guajardomerchan@us.bosch.com`, and `thanghoang@vt.edu` — Virginia Tech and Bosch Research.

## What the current abstract says

Quoted from the ePrint `og:description` fetched 2026-10-21 (page `article:modified_time` 2026-10-13T15:30:03Z):

> ESCAPE radically reduces end-to-end latency to under a second for 1-8 TiB database sizes and 8-16 KiB entries, achieving up to two orders of magnitude lower bandwidth and up to three orders of magnitude lower computation than state-of-the-art PIR.

The September vault reading of this paper was "2× lower bandwidth / 3× lower compute". That sentence is not what the live abstract says. This note does not retract the older figure — the PDF tables were not re-extracted on 2026-10-21 — but the live abstract is the orders-of-magnitude wording above. Comparisons named in the repository README are lattice PIR (SimplePIR, InsPIRe, VIA) and online-offline PIR (Piano, RMS).

## Implementation

| Field | Value |
|-------|-------|
| Repo | https://github.com/nhdvn/Escape |
| Author account | `nhdvn` (matches `nhd@vt.edu`) |
| Created | 2026-06-11 |
| Last push | 2026-10-06 (`67040e0a50`, message "up") |
| Stars / forks | 1 / 1 (2026-10-21) |
| License | MIT |
| Language | C, AVX-512 IFMA52 path (`compress/_m512.c`); GMP fallback (`compress/_gmpz.c`) |
| Homepage | https://eprint.iacr.org/2026/2033.pdf |
| Not a VT or Bosch org repo | Confirmed 2026-10-21. GitHub search for an organization mirror did not surface one. |

The README states the code is an academic proof of concept, has not had careful review, and is **not ready for production**. Hardware notes in that README: x86-64 with AVX-512 IFMA52, AVX-512DQ, and AES-NI; 36 cores recommended; 16 GiB RAM for default settings; about 128 GiB for the largest (64 KiB entries, \(N = 2^{30}\), about 82 GiB). Timings in the paper use the IFMA52 path. A CPU without IFMA52 still builds, via GMP, and will not match those timings.

There was **no commit between 2026-10-14 and 2026-10-21**. The Oct 14 sweep looked for a repository named `escaper-extension` and did not record this URL.

## Artifact

Zenodo record [10.5281/zenodo.22844980](https://doi.org/10.5281/zenodo.22844980), fetched 2026-10-21:

- Title: ESCAPE: Efficient Single-Server Online-Offline PIR without Periodic Preprocessing
- Creators: Nguyen, Hoang-Dung; Guajardo, Jorge; Hoang, Thang
- `publication_date`: **2026-09-19**
- Description cites the ePrint and **IEEE S&P 2027**

The README says that DOI is release v1 from commit `3c0048f` (2026-09-19) and that the S&P 2027 artifact committee evaluated it. The Zenodo API confirms the DOI, the date, the creators, and the S&P 2027 phrase in the description. It does not, by itself, show the committee report.

## Trade-offs

- **No periodic rebuild** is the deployment point. Piano-class online-offline PIR spends a full hint refresh after a query budget. ESCAPE's thesis is that a hint entry can be replaced in sublinear time, so the client hint survives across queries.
- **Two cryptosystems.** Query hiding is LWE. Answer compression is Paillier. That is a classical-sized response, not a post-quantum one. A deployment that wants PQ response compression does not get it from this construction as described.
- **Hardware floor.** The paper numbers are an AVX-512 IFMA52 measurement. The GMP fallback is a portability path, not the evaluated path.
- **Not production.** One star, one fork, author-maintained, explicit README warning. S&P 2027 acceptance is a venue stamp, not an operational deployment.
- **Abstract drift.** September notes in this library used 2× / 3×. The abstract after the 2026-10-13 revision uses orders of magnitude. Cite the abstract date when repeating either figure.

## Evidence at a glance

| Claim | Source | Date |
|-------|--------|------|
| IEEE S&P 2027, minor revision | ePrint 2026/2033 publication info | page modified 2026-10-13 |
| Received 2026-09-14; 3 revisions, last 2026-10-13 | ePrint history block | 2026-10-21 fetch |
| Repo `nhdvn/Escape`, MIT, last push 2026-10-06, 1 star, 1 fork | GitHub API + README | 2026-10-21 |
| Zenodo DOI, creators, 2026-09-19, S&P 2027 in the description | Zenodo API `records/22844980` | 2026-10-21 |
| Under 1 s for 1–8 TiB; orders-of-magnitude bandwidth and compute | ePrint `og:description` | modified 2026-10-13 |
| Not production; IFMA52 path is the measured one | README | commit 2026-10-06 |
