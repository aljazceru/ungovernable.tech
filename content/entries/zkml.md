---
title: "ZKML: Zero-Knowledge Machine Learning"
slug: zkml
type: deep-dive
pillars: ["zk", "compute"]
readiness: experimental
description: "ZKML proves that a specific model produced a specific output without revealing the model or the input: techniques, costs and current limits."
dek: "Cryptographic proofs that a specific model produced a specific output for a specific input, without revealing the model, the input, or both. The intersection of ZK and ML is shifting from \"research toy\" to \"deployed primitive\" in 2024-2026, with concrete production applications in confidential AI inference, attested AI agents, and verifiable machine-learning pipelines."
updated: 2026-11-18
created: 2026-04-25
origin: vault
source: "09-Zero-Knowledge/ZKML.md"
aliases: ["ZK Machine Learning", "Verifiable ML"]
tags: ["zkml", "zk", "machine-learning", "ezkl", "risc-zero", "deep-dive", "ai"]
---

## What ZKML provides

Three orthogonal properties; pick which combinations you need:

| Goal | Hides input | Hides model | Proves output |
|------|-------------|-------------|---------------|
| **Verify-only** | No | No | Yes |
| **Private-input verification** | Yes | No | Yes |
| **Private-model verification** | No | Yes | Yes |
| **Fully private inference** | Yes | Yes | Yes |

The most common ZKML pattern in production is verify-only. A user (or auditor) wants to know "this output came from running model M on input X". Neither input nor model is private, but the user wants cryptographic proof rather than the operator's word.

For full privacy, ZKML competes (and composes) with FHE and TEEs:

| Technique | Hides | Trust |
|-----------|-------|-------|
| **ZKML** | Witness from verifier (model and/or input) | Math + prover correctness |
| **FHE** | Plaintext from compute provider | Math (lattice hardness) |
| **TEE** | RAM from cloud / OS / hypervisor | Hardware vendor |

## The cost problem

A medium-sized neural network forward pass involves billions of arithmetic operations. Naively SNARKing a forward pass produces an enormous circuit. The 2022 state of the art could prove a small CNN inference in tens of minutes; large transformers were impossible.

Folding schemes ([Folding Schemes](/kb/folding-schemes/)) and lookup arguments changed this. Per-layer or per-operation folding lets you prove inference incrementally. Lookup arguments make non-arithmetic operations (ReLU, softmax, attention) cheap.

By 2024-2026, ZKML proving for small-to-medium models is practical:

- ResNet-50 in seconds to minutes.
- BERT-base in tens of minutes.
- Small transformers (~7B params) in hours, with hardware acceleration.
- Frontier-scale (~70B+) still impractical for full proofs.

## Major ZKML frameworks (2026)

### DeepProve

Lagrange Labs' framework for proving full LLM inference end-to-end, using sum-check and lookup arguments (logup GKR) rather than in-circuit computation of the inference itself. **Open source since 2026-06-03**; paper at ePrint 2026/1112 (CCS 2026). Handles ONNX, safetensors and GGUF. Detailed numbers and the mechanism are in the Currency section below.

### EZKL

Open-source, Halo2-based ZKML compiler. Takes ONNX models as input; generates Halo2 circuits for inference proving. Used in production for verifiable model serving, on-chain ML, and AI auditing. Latest release **v23.0.5 (2026-02-20)**. Still the default for circuit-based ZKML of small-to-medium models.

Workflow:

```
your_model.onnx ─► ezkl ─► Halo2 circuit + setup
inference call → ezkl prove → SNARK proof of (input, output, model_hash)
on-chain or off-chain verifier checks proof
```

Strong tooling; the most-used ZKML framework in production.

### Risc0 / SP1 / Jolt for ML

Rather than compile the model into a custom ZK circuit, run it inside a RISC-V zkVM. Trade-off: simpler developer experience (just regular code), worse performance than circuit-specific provers like EZKL.

For small or experimental models, this is the path of least resistance.

### Giza

ZKML platform built on Cairo / StarkNet. Targets verifiable AI agents on-chain. **Status 2026-11-18: the Orion repository is archived and no longer maintained**; the successor is LuminAIR, a Rust framework using a custom AIR proved with the STWO prover. Treat Orion as a legacy dependency and do not start new work on it.

### Modulus Labs

Production ZKML for on-chain AI services. Demonstrated verifiable inference for trading bots, DAO decision-makers, and AI-driven oracle systems.

### Lattigo + ZK / hybrid systems

Some research combines lattice-based ML primitives (FHE-style) with ZK for the proving layer.

## Use cases

### Verifiable LLM endpoint

Pattern: a model owner publishes the model hash; the inference operator generates a ZK proof that "this output came from running model M on input X." The user verifies the proof and decrypts the output.

Composition:

```
Model owner ─► commit model hash on-chain
User       ─► input → operator's API
Operator  ─► run inference, generate ZK proof of (input, output, model_hash)
User       ─► verify proof, accept output
```

This is the verify-only pattern. For input privacy, combine with TEE or FHE.

### On-chain AI agents

A smart contract acts as a buyer or arbitrator that needs AI judgment. A ZKML proof lets the contract verify "this AI's judgment came from running this model on these inputs" without trusting the AI service. Used for: oracle computations, prediction markets, verifiable ML-driven yield strategies.

### Privacy-preserving model serving

A medical model is run on patient data; the patient gets a diagnosis with proof of correct execution. Combine with FHE or TEE for input privacy. ZKML proves the diagnosis came from the agreed model; FHE / TEE keeps the input data confidential.

### Verifiable model audits

A regulator wants to verify that a deployed model is the same as the one passed audit. Hash the model post-audit; require ZKML proofs that production inferences come from that hash.

### AI-output watermarking and attribution

Combined with cryptographic signatures, ZKML can prove "this output came from this model at this time", a content-attribution primitive useful in disputes about generated content.

## Architecture patterns

### ZKML + TEE

Operator runs the model in a TEE (TDX + H100 CC), generating an attested TLS endpoint. The TEE also generates a ZKML proof for each inference. The ZK proof can be verified by parties that don't trust the hardware vendor; the TEE attestation guarantees the proof was generated honestly.

Result: defense in depth. TEE for confidentiality, ZK for verifiability without TEE trust.

### ZKML + FHE

Input encrypted under FHE; operator runs the model homomorphically; outputs encrypted ciphertext. ZKML proof certifies the homomorphic computation matches the agreed model. (This is essentially **vFHE** ([FHE Bootstrapping and Verification](/kb/fhe-bootstrapping-and-verification/)) specialized to ML circuits.)

### ZKML standalone

For verify-only use cases where input and model aren't sensitive, just proving the model ran correctly. Cheapest ZKML option.

## Performance snapshot

### Circuit-based (early 2026)

| Model | Framework | Prove time | Proof size |
|-------|-----------|-----------|-----------|
| MLP (tiny) | EZKL | seconds | ~10 KB |
| ResNet-50 | EZKL | minutes | ~30 KB |
| BERT-base | EZKL or zkVM | tens of minutes | ~50 KB |
| Llama-7B (research) | Specialized provers | hours | ~100 KB |
| Frontier (Llama-70B+) | Outside practical proving range today | — | — |

GPU acceleration (Cysic, Ingonyama) reduces these by 10-50x for supported pipelines. Folding schemes are bringing per-layer costs down.

### Sequence-level (2026-11-18, DeepProve)

| Model | Sequence | Prove time | Verify | Proof size | Throughput |
|---|---|---|---|---|---|
| GPT-2 | 512 tokens | 7.6 min | 1.3 s | 10.7 MiB | 67 tokens/min |
| Gemma 3 | 512 tokens | 19 min | 4.3 s | 27 MiB | 27 tokens/min |

24-core / 504 GB CPU server, single machine. These throughputs (512 tokens divided by prove time) are lower than the headline 174 and 86 tokens/min in the ePrint abstract, and the sources do not state a common configuration, so do not mix the two sets of figures. Distributed proving scales throughput to 1855 tokens/min per the ePrint paper. See the Currency section.

## Trade-offs

### Strengths

- Cryptographic verification of ML, no operator trust required.
- Composable with FHE and TEEs for orthogonal protections.
- Production tooling maturing rapidly (EZKL, Modulus, Giza).
- Auditable AI. Regulators and users can verify deployed models.

### Limitations

- Prover cost. Minutes-to-hours for non-trivial models — DeepProve's own figures are 7.6 min for GPT-2 and 19 min for Gemma 3 at 512 tokens on a 24-core / 504 GB CPU server.
- Frontier-scale is demonstrated, not practical. A Llama-3 70B inference is listed as verified on Lagrange's live dashboard, but the proof size and prover cost for that scale are not published; treat 70B as a demonstration, not a deployment option.
- Proof size grows with sequence length. Full-sequence proofs run to 10.7 MiB (GPT-2) and 27 MiB (Gemma 3) at 512 tokens, three orders of magnitude above the per-token generation of the previous wave.
- Quantization required. ZKML works in fixed-point fields, not floats. Models must be quantized; precision loss can affect output. DeepProve reports ≥99.6% cosine similarity to the floating-point baseline at 12-bit quantization for GPT-2.
- Trusted setup for some Halo2 deployments (mitigated by transparent variants).
- Operational complexity. Managing model hashes, circuit setups, and verifier contracts adds infrastructure burden.

## Attack surface

| Attack | Mitigation |
|--------|-----------|
| Quantization-induced output divergence | Match quantization scheme prove-side and inference-side; deterministic models |
| Prover supplies wrong input commitment | Bind input to public commitment; verifier checks |
| Model substitution | Model hash committed publicly; verifier checks |
| Soundness bug in circuit | Audit circuit code; formal verification |
| Side-channel on prover | Constant-time proving libraries |
| Model exfiltration via inference oracle | Compose with FHE / TEE for input privacy |

## Recent developments (2024-2026)

- EZKL stabilizes as the production ZKML framework.
- Folding-based ZKML brings per-layer proving into reach.
- GPU prover acceleration drops prove times by 10-50x.
- Verifiable AI agents on-chain (Modulus, Giza demonstrations).
- AI watermarking plus ZKML combinations explored for content-attribution.
- Model-on-FHE-with-ZK research for full vFHE ML.

## Currency (2026-11-18)

Read on 2026-11-18 from the projects' own repositories, release feeds and the IACR ePrint archive. The 2026-04-25 snapshot above predates the field's most important change and overstates two things.

### DeepProve is the new frontier, and it is open source

**DeepProve** (Lagrange Labs) is the first system to verify *full* LLM inference end-to-end. The paper is **ePrint 2026/1112**, *DeepProve: Verifiable End-to-End Large Language Model Inference* (Gailly, Hishon-Rezaizadeh, Liu, Mainardi, Papadopoulos, Papamanthou, Pappas, Srinivasan, Youell, Zhang; approved 2026-06-02, published at **CCS 2026**). The abstract states the results directly: DeepProve "can prove inference of GPT-2 and Gemma 3 at approximately **174 and 86 tokens per minute**, respectively, which is **20-60 faster than the state of the art**, without any significant loss in accuracy. Verification takes only **1 to 3.7 seconds**. With distributed proving, DeepProve can further improve the prover time while reducing the memory requirements for individual machines. With distributed proving, DeepProve can scale the throughput to **1855 tokens per minute**."

The mechanism is the interesting part and it reverses the older assumption in this note. DeepProve does **not** encode the inference computation in-circuit, because that "would require either circuit size quadratic in the sequence length or costly in-circuit modelling of RAM operations". It certifies the correctness of the *output sequence* instead, using the sum-check protocol and lookup arguments (logup GKR) — which is why proving time is sublinear in model size. The building blocks covered are multi-head attention and layer normalization for GPT-2, and grouped-query attention, RMS normalization and rotary positional embeddings for Gemma 3. Prior work was narrower: zkGPT (USENIX'25) proved a single token, and zkLLM (CCS'24) proved only a component such as Softmax.

Lagrange open-sourced the system on **2026-06-03** ("DeepProve is now open source", lagrange.dev), with ONNX, safetensors and GGUF model support, a live proof dashboard, and a claim of "up to 60x faster than the prior zkML state-of-the-art, with 671x faster verification". The repository (`Lagrange-Labs/deep-prove`) gives the reproducible single-machine figures on a **24-core / 504 GB CPU server**:

| Model | Sequence | Prove time | Verify | Proof size | Throughput |
|---|---|---|---|---|---|
| GPT-2 | 512 tokens | 7.6 min | 1.3 s | 10.7 MiB | 1.12 tokens/s (67 tokens/min) |
| Gemma 3 | 512 tokens | 19 min | 4.3 s | 27 MiB | 0.45 tokens/s (27 tokens/min) |

Confirmed working models are **GPT-2, Gemma 3 and Llama 2**, with all transformer layers proven end-to-end from token embeddings to next-token argmax; MLP and CNN inference is also supported. The project reports being "10–30× faster than the previous published state of the art (e.g. zkGPT reports ≈ 0.05 tokens/s on similar hardware)" and accuracy "≥99.6% cosine similarity to the floating-point baseline at 12-bit quantization (GPT-2)". Horizontal proof distribution and GPU acceleration are supported today; GPU worker clusters are on the roadmap.

**Two corrections to the tables above.** First, the "Performance snapshot (early 2026)" table's proof sizes (~10–100 KB) are the *old* generation and no longer describe the frontier: DeepProve's own figures are **10.7 MiB for GPT-2 and 27 MiB for Gemma 3** — two to three orders of magnitude larger, because the proof now covers the whole sequence rather than one token. Second, the line "Frontier-scale (~70B+) still impractical for full proofs" needs qualification: Lagrange's live dashboard lists a **Llama-3 70B** inference (80 layers) and **Gemma-3 27B** (62 layers) as verified, so 70B is being demonstrated end-to-end — at a cost in proof size and prover time that the dashboard does not publish. The honest 2026 statement is that *feasibility* has been solved and *cost* has not.

### EZKL is still the circuit-based default — and it is faster than advertised

EZKL's latest release is **v23.0.5 (2026-02-20)**, following v23.0.4 (2026-01-17) and v23.0.3 (2025-10-26); the last commit to `main` is dated 2026-02-20. The release cadence is slow, which matches the project's framing as a stabilised baseline rather than a fast-moving one.

EZKL published its own comparative benchmark against **RISC Zero's SmartCore ML** and **Giza's Orion** (with its own disclaimer that "this benchmarking was conducted by the team at EZKL and includes the EZKL framework", and a request for independent replication). On four model types — linear regression, random forest classification, SVM classification and tree-ensemble regression — EZKL was on average **2.92× faster than Orion and 65.88× faster than RISC Zero**, and used **63.95% less memory than Orion and 98.13% less than RISC Zero**. Per-model: linear regression 0.118 s vs Orion 0.548 s vs RISC Zero 10.028 s; random forest 6.161 s vs RISC Zero 173.398 s (Orion excluded on out-of-memory errors); SVM 0.318 s vs 0.667 s vs 37.453 s; tree ensemble 0.308 s vs 0.961 s vs 10.062 s. The benchmark also excludes **Modulus Labs' Remainder** as "closed-source at the time of writing", **Aleo's Transpiler** for limited architecture coverage, and Ritual, Inference Labs, Spectral and Vanna Labs "as these additional frameworks all utilize the EZKL engine for inference, and therefore present redundant benchmarking".

A caution worth keeping: those benchmark models are small classical ML models, not transformers. The benchmark's own analysis notes a real accuracy/performance tension — RISC Zero handles f64-to-integer quantization internally, while EZKL exposes an adjustable fixed-point scaling factor, and Orion requires the tensor type to be set explicitly — so the accuracy comparison is not a like-for-like like the timings.

### Framework status changes the note's list

- **Giza's Orion is archived.** The repository banner reads: "This project has been archived and is no longer maintained. We're now developing **LuminAIR**, a new and super-efficient zkML framework based on a custom AIR, proven with the **STWO Prover**." Orion was the ONNX-in-Cairo STARK framework this note listed as Giza's offering; the successor is a Rust framework with a custom AIR. Orion's last repository update was 2025-03-03.
- **World's Remainder** (Tools for Humanity) is a distinct GKR + Hyrax prover, open-sourced **2026-02-02** as `worldcoin/Remainder_CE`, with a companion Remainder Book. It targets on-device proof over private data — the IrisCode upgrade pipeline is the named use case — and treats GKR as a general "claim-reduction" framework supporting structured layers, gate layers and dataparallel layers. Note the name collision: **Modulus Labs also had a prover called Remainder**, and it is a different system. Do not conflate them.
- **RISC Zero and SP1** moved to **risc0 v3.1.0 (2026-11-10)** and **SP1 v6.10.0 (2026-10-23)**, as already recorded in [Folding Schemes](/kb/folding-schemes/).

### What this changes for a reader choosing a framework

The short version: **EZKL for circuit-based ZKML of small-to-medium models, DeepProve for full LLM inference, and a zkVM (RISC Zero, SP1) for general-purpose Rust code.** The 2024–2025 framing that "zkVMs replaced hand-written circuits" is now only half true — the frontier moved to a GKR-family approach that sits between the two, proving output sequences rather than in-circuit computations. Giza's Orion should no longer be recommended for new work.

## Primary sources

- Liu, Xie, Zhang, *zkCNN: Zero-knowledge Proofs for Convolutional Neural Networks*, CCS 2021.
- Gailly, Hishon-Rezaizadeh, Liu, Mainardi, Papadopoulos, Papamanthou, Pappas, Srinivasan, Youell, Zhang, *DeepProve: Verifiable End-to-End Large Language Model Inference*, ePrint 2026/1112, CCS 2026 — [eprint.iacr.org/2026/1112](https://eprint.iacr.org/2026/1112).
- Lagrange Labs, *DeepProve is now open source*, 2026-06-03 — [lagrange.dev/blog/deepprove-is-now-open-source](https://lagrange.dev/blog/deepprove-is-now-open-source).
- Lagrange-Labs/deep-prove — [github.com/Lagrange-Labs/deep-prove](https://github.com/Lagrange-Labs/deep-prove) (benchmark table and supported models).
- ZKonduit / EZKL — [github.com/zkonduit/ezkl](https://github.com/zkonduit/ezkl); benchmark: [blog.ezkl.xyz/post/benchmarks](https://blog.ezkl.xyz/post/benchmarks).
- Tools for Humanity, *Remainder: World's GKR prover for ML and more*, 2026-02-02 — [world.org/blog/engineering/world-zkgpu-for-ml-and-more](https://world.org/blog/engineering/world-zkgpu-for-ml-and-more); code: [github.com/worldcoin/Remainder_CE](https://github.com/worldcoin/Remainder_CE).
- Modulus Labs — [moduluslabs.xyz](https://moduluslabs.xyz).
- Giza — [gizatech.xyz](https://gizatech.xyz). Note: the Orion repository is archived and unmaintained; the successor is LuminAIR (custom AIR, STWO prover).
- Risc0 / SP1 / Jolt for ML.
- *zkML survey* (assorted 2024-2025 papers — see arXiv `cs.CR` cross-listings).
