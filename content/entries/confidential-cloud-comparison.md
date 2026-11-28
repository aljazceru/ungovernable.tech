---
title: "Confidential Computing Across Cloud Providers"
slug: confidential-cloud-comparison
type: comparison
pillars: ["confidential"]
readiness: usable
description: "Confidential computing across AWS, Azure, Google Cloud and others: which silicon each uses, what attestation you get, and what the marketing omits."
dek: "Which cloud does what, with which silicon, and what you actually get when the marketing page says \"confidential.\""
updated: 2026-10-25
created: 2026-04-17
origin: vault
source: "01-Confidential-Computing/Cloud-Provider-Comparison.md"
aliases: ["Cloud CC Comparison"]
tags: ["cloud", "azure", "aws", "gcp", "oracle", "confidential-computing", "comparison"]
---

State: November 2026. This space moves quarterly; verify before committing.

## Capability matrix

| Capability                                           | Azure                              | AWS                                                                    | GCP                                              | Oracle OCI             | IBM Cloud              | Alibaba          |
| ---------------------------------------------------- | ---------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------ | ---------------------- | ---------------------- | ---------------- |
| **Intel SGX (app enclaves)**                         | DCsv3 (GA)                         | — (deprecated in cloud)                                                | —                                                | —                      | —                      | ECS ebmre6p (GA) |
| **Intel TDX (CVM)**                                  | DCesv5 (GA)                        | Roadmap                                                                | c3-standard-* (TDX), c3-*-lssd (GA 2026-09-02), c4-standard-* (GA 2026-09-23) | —                      | LinuxONE-adjacent only | ECS g8i (GA)     |
| **AMD SEV-SNP (CVM)**                                | DCasv5 / ECasv5 (GA)               | Selected M6a/C6a/R6a sizes; check tenancy and region requirements | N2D Milan (GA June 2024); C3D uses SEV (not SNP) | E5 (GA)                | — | ECS g7a (GA)     |
| **NVIDIA H100 CC**                                   | NCC H100 v5 (GA)                   | — (roadmap; no NVIDIA CC SKU found in AWS docs 2026-09-12)            | A3 Confidential (GA 2025-07-31)                  | BM.GPU.H100.CC (GA)    | —                      | —                |
| **Nitro Enclaves (non-DRAM-encrypted VM isolation)** | —                                  | Supported Nitro instance types, with exclusions                                               | —                                                | —                      | —                      | —                |
| **Attestation service**                              | Microsoft Azure Attestation (MAA)  | KMS attestation conditions + Nitro attestation                         | Confidential Space attestation                   | OCI attestation (beta) | HPVS attestation       | Alibaba-specific |
| **Key release service**                              | Azure Key Vault Secure Key Release | AWS KMS with attestation conditions                                    | GCP KMS + Confidential Space                     | OCI Vault              | HPCS                   | KMS              |
| **Confidential Containers / CoCo support**           | AKS CoCo preview                   | EKS via peer-pods (community)                                          | GKE Confidential GKE Nodes (SNP)                 | OKE (community)        | IBM HPVS               | ACK              |
| **Confidential GKE / AKS at scale**                  | AKS Confidential                   | EKS (partial)                                                          | GKE Confidential Nodes GA                        | OKE CC                 | —                      | ACK              |

## Provider-specific notes

### Microsoft Azure

- The broadest SKU catalog. Currently the only public cloud with SGX, TDX, SEV-SNP, and H100 CC at the same time.
- Azure Attestation (MAA) is mature, multi-platform, and returns a JWT a relying party can verify.
- Secure Key Release (SKR) in Key Vault with Managed HSM is the strongest KMS-gating story among the majors.
- Confidential AKS integrates CoCo and Kata.
- Caveat: MAA is an Azure-operated verifier. For strongest assurance, verify raw quotes against Intel/AMD directly, not via MAA alone.

### AWS

- Nitro Enclaves are AWS's in-house solution: isolated mini-VMs carved out of a parent EC2 instance, with signed attestation documents. Not encrypted DRAM. Isolation is hypervisor- and silicon-level via Nitro, not memory encryption. For many threat models this is enough because the Nitro hypervisor is smaller and more trusted than a general-purpose hypervisor, but it is a different model than SGX/TDX/SEV-SNP.
- AWS documents SEV-SNP support for selected M6a, C6a and R6a configurations, with separate requirements for Shared, Dedicated Instance and Dedicated Host tenancy.
- KMS plus Nitro attestation conditions is the cleanest KMS-gated-key pattern in the industry. A single IAM policy clause can enforce "only release key to enclave with PCR0=X."
- **EC2 Instance Attestation** (announced at re:Invent 2025) brings attestation to the EC2 instance itself, not only to a Nitro Enclave carved out of it.
- No GA H100 CC yet. **A search of AWS documentation on 2026-09-12 found no NVIDIA Confidential Computing SKU** — Nitro Enclaves pass no GPU through into an enclave at all, so tensors crossing PCIe into GPU memory stay outside the enclave boundary. That is a design property of Nitro, not a defect. Watch Trainium and Inferentia; AWS is building in-house confidential accelerators.

### Google Cloud

- Pioneered public-cloud SEV-based Confidential VMs in 2020.
- Confidential Space is a serverless-style product that packages a hardened Confidential VM, attestation, and workload identity federation to GCP APIs. A good default for multi-party computation and attested workloads.
- GKE Confidential Nodes provides SNP nodes at scale. **TDX is no longer preview**: `c3-standard-*` was GA in September 2024, `c3-standard-*-lssd` went GA on 2026-09-02, and `c4-standard-*` (6th Gen Intel Xeon) went GA on 2026-09-23.
- **A3 Confidential is GA**, not preview — `a3-highgpu-1g` (Sapphire Rapids + Intel TDX + 1 NVIDIA H100) reached GA on 2025-07-31 after a Preview since 2025-04-25. It is available in three zones (europe-west4-c, us-central1-a, us-east5-a).
- **A second GPU path opened in August 2026**: `g4-standard-48` went GA on 2026-08-07 with 5th Gen AMD EPYC Turin, AMD SEV, and 1 NVIDIA RTX PRO 6000 — a workstation-class Blackwell GPU under a confidential-VM host, in Preview from 2026-06-16. Confidential G4 VMs and Confidential GKE Nodes on the same hardware are in preview.
- **Confidential Space on H100 is GA** (image 260400, 2026-04-29); **H100 with Intel Trust Authority attestation is GA** (image 260800, 2026-09-15), and ITA became an independent attestation verifier in image 260500 (2026-05-20). Confidential Space on Intel TDX (C3) went GA on 2025-03-31.
- **Live migration is GA** on C3D-based Confidential VMs (2026-04-07) — planned hardware maintenance without interrupting workloads or exposing encrypted guest memory.
- **TPU 8tx is the first cloud TPU with hardware-enforced confidential computing** (AMD announcement, 2026-11-09): 5th Gen AMD EPYC hosts, with AMD SEV extending protection from CPU memory across the PCIe path to the accelerator. This is the item that changes the "no confidential accelerator outside a GPU box" assumption.
- **Apple Private Cloud Compute now runs on Google Cloud**, combining Intel TDX, NVIDIA Confidential Computing on Blackwell, the Titanium security architecture and a co-engineered open-source host stack.
- Security bulletins to watch: GCP-2026-053 (Intel TDX firmware, 2026-08-11), GCP-2026-021 (AMD SEV-SNP, 2026-04-14), GCP-2026-008 (Intel TDX firmware, 2026-02-10). Also note the **v4 attestation report** change for SEV-SNP after the October 2025 firmware update — parsers built for v3 can break; `go-sev-guest` v0.14.0 or above is required.
- Known issue: from August 2026, AMD SEV-SNP Confidential VMs may have longer boot times and performance changes from a guest kernel migration, expected to resolve by November 2026. AMD SEV and Intel TDX are unaffected.

### Oracle OCI

- Fewer SKUs but aggressive on H100 CC bare metal. Notable because you own the whole node, removing co-tenant side channels.
- OCI Vault and attestation are less mature than Azure or AWS; you will do more plumbing.

### IBM Cloud

- Hyper Protect Virtual Servers use IBM Z Secure Execution (s390x), a different TEE history from x86 with strong pedigree for regulated finance and health.
- Not relevant to NVIDIA GPU confidential inference today.

### Alibaba / Tencent / Huawei

- Alibaba ECS has SGX, TDX, and SNP offerings. Attestation collateral flows through Alibaba's own services. Relevant for APAC deployments; audit the trust chain carefully because the operator's verifier is also the cloud operator.

### Decentralized and specialist operators

- Phala, Marlin, Oasis, Secret Network, Fluence: TEE marketplaces where nodes are community-operated, attestation is verified on-chain, and payment is usually crypto.
- CoreWeave, Lambda, Crusoe, TensorWave: GPU-specialist clouds. H100/H200 CC availability varies, and these often require bring-your-own orchestration.
- Tinfoil, Edgeless, Anjuna, Fortanix: layer atop the majors with hardened images and attestation UX.

## Choosing a provider

| You care about… | Go with |
|---|---|
| Fastest path to confidential LLM inference | Azure NCC H100 v5 or GCP A3 Confidential |
| Strongest KMS-gating UX | AWS KMS + Nitro Enclaves / SNP |
| Confidential Kubernetes at scale | GCP Confidential GKE or Azure Confidential AKS |
| Bare-metal, no co-tenancy | Oracle OCI or CoreWeave |
| Regulated finance/healthcare (EU/US) | Azure Confidential + Fortanix, or IBM HPVS |
| Minimum trust in cloud operator | Decentralized TEE marketplace (Phala, Marlin) + third-party verifier |
| Open-weights LLM for end users | Tinfoil, Phala, or self-host on Azure/GCP with an open verifier |

## The trust-is-not-free small print

Every cloud provider controls:
- The BIOS and bootloader you cannot audit remotely (though they are measured and attested).
- The attestation service endpoints (unless you bring your own verifier).
- Key management infrastructure (unless you use split-key or external KMS).
- Network routing and egress logging. TEEs do not hide traffic metadata.
- Supply-chain access to silicon. A cloud can in principle receive silicon the vendor is not shipping elsewhere.

Confidential computing reduces the cloud's plaintext-access surface dramatically; it does not remove the cloud from your threat model. Pair with transparency logs, multi-vendor quorum, or on-chain verification when you need to actually minimize cloud trust.

## Primary sources

- [Azure confidential computing products](https://learn.microsoft.com/en-us/azure/confidential-computing/overview-azure-products)
- [AWS EC2: AMD SEV-SNP](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sev-snp.html)
- [AWS Nitro Enclaves requirements](https://docs.aws.amazon.com/enclaves/latest/user/nitro-enclave.html)
- [Google Cloud Confidential VM supported configurations](https://cloud.google.com/confidential-computing/confidential-vm/docs/supported-configurations)
- [Google Cloud Confidential Space](https://cloud.google.com/confidential-computing/confidential-space/docs/confidential-space-overview)
- [Oracle Cloud confidential computing](https://docs.oracle.com/en-us/iaas/Content/Compute/References/confidential_compute.htm)
- [IBM Hyper Protect Virtual Servers](https://cloud.ibm.com/docs/vpc?topic=vpc-about-se)
