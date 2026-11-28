---
title: "Confidential Containers (CoCo)"
slug: confidential-containers
type: deep-dive
pillars: ["confidential"]
readiness: usable
description: "Confidential Containers (CoCo) runs Kubernetes pods inside confidential VMs with attestation and key release: architecture, components and caveats."
dek: "The CNCF project that makes confidential VMs look like ordinary Kubernetes pods, paired with an attestation-gated secret-release service that makes the whole thing safe to deploy."
updated: 2026-10-25
created: 2026-04-17
origin: vault
source: "01-Confidential-Computing/Confidential-Containers.md"
aliases: ["CoCo", "Confidential Kubernetes"]
tags: ["coco", "confidential-containers", "kata", "kubernetes", "tee", "trustee", "kbs"]
---

Home: `github.com/confidential-containers`.

## Why CoCo exists

Container ecosystems assume the node is the trust boundary: kubelet reads secrets, the container runtime sees plaintext, and the node OS has full memory access. In a TEE world, the pod (or even the container) is the trust boundary, and the node is untrusted. CoCo is the glue that makes K8s schedulers, CRI runtimes, image pullers, and secret injectors respect that inversion.

## Stack

```
┌───────────────────────────────────────────────┐
│  Kubernetes control plane (untrusted)          │
└───────────────────────────────────────────────┘
                │
                ▼
┌───────────────────────────────────────────────┐
│  Worker node (untrusted OS)                    │
│  ┌─────────────────────────────────────────┐  │
│  │ containerd + CoCo shim (Kata)           │  │
│  └──────────────┬──────────────────────────┘  │
│                 │ launches                     │
│                 ▼                              │
│  ┌─────────────────────────────────────────┐  │
│  │  Confidential VM (TDX / SEV-SNP)        │  │
│  │  ┌───────────────────────────────────┐  │  │
│  │  │  Kata-agent (measured in RTMR)    │  │  │
│  │  │  + attestation-agent              │  │  │
│  │  │  + image puller + decryptor       │  │  │
│  │  └───────────────────────────────────┘  │  │
│  │  ┌───────────────────────────────────┐  │  │
│  │  │  Workload container(s)            │  │  │
│  │  └───────────────────────────────────┘  │  │
│  └─────────────────────────────────────────┘  │
└───────────────────────────────────────────────┘
                │ attested channel
                ▼
┌───────────────────────────────────────────────┐
│  Trustee (out-of-band, operator-owned or       │
│  third-party)                                  │
│    - Key Broker Service (KBS)                  │
│    - Attestation Service (AS)                 │
│    - Reference Value Provider Service (RVPS)   │
│    - Resource repository (secrets, keys)      │
└───────────────────────────────────────────────┘
```

### Core components

| Component | Role |
|---|---|
| **Kata Containers** | VM-per-pod runtime. CoCo uses a hardened Kata variant that launches *confidential* VMs (TDX/SNP) instead of normal KVM. |
| **Kata-agent** | Tiny agent inside the CVM that talks to the host shim over a hardened vsock channel; measured into RTMR. |
| **Attestation-agent** | Client-side of RATS; collects evidence (TDX quote, SNP report, etc.) and talks to the KBS. |
| **Image puller** | Pulls OCI images *inside* the CVM (not on the untrusted host), supports encrypted images (OCIcrypt / skopeo encrypt). |
| **Trustee** | The relying-party services: KBS, Attestation Service, RVPS (known-good measurements), resource store. |
| **KBS (Key Broker Service)** | Single gateway the attestation-agent talks to; returns keys, secrets, or encrypted resources only after the Attestation Service approves the evidence. |
| **Peer-pods** | CoCo mode where the CVM runs on a *different* host (e.g., a managed confidential VM instance in the cloud) because the K8s worker itself may not have TDX/SNP. The shim becomes a thin broker. |

### Threat model

Trusted: silicon and firmware vendors, the Trustee operator (or, better, a split-Trustee or transparency-logged Trustee), and the build pipeline for the workload image and the CoCo guest rootfs.

Untrusted: everything else. K8s control plane, kubelet, host OS, worker-node admin, container registry (encrypted images), and network.

## What actually gets measured

On launch of a confidential pod:

1. MRTD (TDX) or launch digest (SNP) = hash of the initial VM image plus OVMF plus initial kernel.
2. RTMR[0..3] extended with: kernel cmdline, initrd, Kata rootfs hash, agent policy.
3. Agent policy (OPA-style) hashed in. This decides which kubelet RPCs the agent accepts. Critical, because without policy the untrusted kubelet can call `ExecProcess` into the enclave and read everything.

The workload container image itself is typically pulled and verified at runtime:
- Image signed via Cosign or Notation; signature checked inside the enclave.
- Optionally encrypted with OCIcrypt; the decryption key is released by KBS only after attestation.

## Agent policy (the detail that makes or breaks the security claim)

Kubernetes routinely does things the TEE's threat model says should not be allowed: `kubectl exec`, `kubectl cp`, reading logs, mounting ConfigMaps the untrusted API server can rewrite. Without restrictions, the untrusted control plane can pull every secret out of the enclave.

Agent policy is a Rego document embedded in the guest image (and therefore measured) that whitelists exactly which kata-agent RPCs are allowed. Typical production policies deny `ExecProcess`, `ReadStreamRequest`, and `WriteStreamRequest`, and tightly constrain mount points. Every deployment must write this policy itself; the default "allow everything" policy exists for dev only and is a footgun.

## Encrypted images

Workflow:

1. Build image, encrypt with `skopeo copy --encryption-key jwe:pub.pem …`, push to registry.
2. Private key lives only in KBS.
3. At pull time, the image puller inside the CVM fetches ciphertext, asks the attestation-agent for the decryption key, KBS verifies the quote and does an RVPS lookup, then releases the key.
4. Plaintext image layers exist only in CVM memory.

Caveat: the OCI registry sees manifests, tags, and layer sizes. Traffic analysis can still reveal which encrypted image was pulled. If that matters, use a private registry in a TEE or pre-embed images.

## Related projects

| Project | Relationship |
|---|---|
| **Edgeless Constellation** | Full K8s distribution where *all* nodes are confidential VMs; complementary to CoCo |
| **Edgeless MarbleRun** | Service mesh for confidential workloads; handles attestation-gated cert issuance |
| **Inclavare / Occlum** | Library-OS approach (SGX-centric); different trade-offs than CoCo's VM approach |
| **Gramine-SGX** | Library OS for unmodified Linux binaries in SGX; predates CoCo, still widely used for tight SGX workloads |
| **Veraison** | An alternative attestation-verification service; distinct from Trustee’s native Attestation Service |
| **Keylime** | Runtime integrity verification (IMA) for confidential and non-confidential hosts; can be combined |

## Production considerations

- Cluster heterogeneity. Not every node will have TDX or SNP. Use node taints plus RuntimeClass so only confidential pods land on confidential nodes. Peer-pods mode sidesteps this by running CVMs on managed cloud confidential-VM instances.
- Startup latency. CVM boot plus attestation plus encrypted image pull typically adds 5-20s to cold start. Pre-warm pods if latency matters.
- Secrets lifecycle. The Trustee must be operated by a party the workload owner (not the cluster operator) trusts. Otherwise you have recreated the trust problem you tried to escape.
- Networking. Service mesh mTLS alone is not enough. The sidecar container can leak plaintext between itself and the app. Either run without a sidecar and do in-app mTLS, or use an attested mesh (MarbleRun, Istio with confidential-aware CA).
- GPU CC inside CoCo. Supported on TDX-based CoCo with H100 CC via device passthrough; the GPU quote must be plumbed into the attestation evidence. Still early in 2026; expect rough edges.

## When not to use CoCo

- Tiny, non-K8s workloads. Direct SGX (Gramine) or a raw confidential VM is simpler.
- Latency-critical sub-1s functions. CVM startup overhead dominates.
- Jobs where the trust boundary is the VM, not the pod. Then Constellation (all-confidential cluster) may be cleaner.
- FHE or MPC workloads where the whole point is no hardware trust. TEEs are the wrong tool.

## Currency (2026-11-03)

Latest tagged release is [v0.23.0](https://github.com/confidential-containers/confidential-containers/releases/tag/v0.23.0). The release notes are dated 2026-09-24; GitHub published the tag on 2026-09-28. The tag list through v0.23.0 has no 1.0. The early-2026 index line that said CoCo was moving from 0.x to 1.x is stale.

v0.23.0 is based on Kata Containers 4.2.0. That Kata release adopts the Rust shim as the default for many runtime classes. Confidential Containers still uses the Go shim and says the transition is later. Trustee and the guest components in this release are v0.22.0. They use KBS protocol v0.4.0. The notes list experimental PQC support for Trustee attestation. Attestation is supported and tested on Intel TDX, AMD SEV-SNP, and IBM SEL. Not every feature is tested on every platform.

Kata's own repository tagged 4.3.1 on 2026-10-21. That tag is not the pin in CoCo v0.23.0. Checked 2026-11-03: `confidential-containers/confidential-containers` had 408 stars and `pushed_at` 2026-10-28. `kata-containers/kata-containers` had 9,063 stars and `pushed_at` 2026-11-02.

## Primary sources

- [Confidential Containers architecture](https://confidentialcontainers.org/docs/architecture/)
- [Trustee implementation and architecture](https://github.com/confidential-containers/trustee)
- [Kata Containers documentation](https://github.com/kata-containers/kata-containers/tree/main/docs)
- [Constellation architecture](https://docs.edgeless.systems/constellation/architecture/overview)
- [OCIcrypt implementation and image encryption](https://github.com/containers/ocicrypt)
- [Confidential Containers: init-data and policy](https://confidentialcontainers.org/docs/features/initdata/)
