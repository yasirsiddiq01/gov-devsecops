# Policy-Gated Authority for AI Agents in DevSecOps

**Repository:** `gov-devsecops`

**Project subtitle:**
*From AI Recommendation to Pipeline Authority: A Deterministic Governance Prototype*

## Purpose

This project examines a technical-governance question:

> Under what evidence, environmental, sensitivity, and authorization conditions should an AI software-engineering agent be permitted to move from proposing an action to performing a consequential DevSecOps action?

The core governance principle is:

> **Generation is not authorization. Capability does not confer operational authority.**

The project implements a deliberately small deterministic governance prototype that separates an AI agent's ability to request or propose an action from permission to execute that action.

## Research Context

The project is motivated by governance-relevant findings reported in:

Mannan, A., Ali, M., Siddiq, Y., Anwar, S., & Noor, M. H. (2026).
*Large Language Models in AI-Augmented DevSecOps Pipelines: Exploring Secure Software Engineering Practices and Architectural Challenges.*

Published article:

https://ijournalar.com/site/index.php/ijar/article/view/84

The earlier study motivates the governance problem but does not validate the authority model implemented in this repository.

No original interview transcripts, coding files, participant-level data, or unpublished study data are used in this project.

## Project Authors

- Yasir Siddiq
- Sadaf Anwar

## Current Status

The minimum deterministic prototype is implemented and integrated into `main`.

**Verified implementation commit:**

`90c67fc50cbfc2abb11876aa8b28d09837bb9d64`

The preserved `policy-engine-v1` branch points to the same verified implementation commit.

The prototype includes:

- structured governance request and decision models;
- deterministic Policy v1.0 evaluation;
- action classification;
- evidence validation;
- prohibited-capability blocking;
- human-approval escalation;
- explicit reason codes;
- JSONL audit records;
- a frozen 15-scenario synthetic evaluation corpus;
- a reproducible CLI demonstration;
- automated tests.

Final implementation verification:

- **62 automated tests passed**
- **15 predefined scenarios evaluated**
- **15 expected outcomes matched**
- `evaluated=15 matched=15`

Policy Version 1.0 is defined in:

`docs/policy_v1.md`

Policy v1.0 was intentionally frozen before implementation and remains unchanged.

## Scope

The prototype evaluates structured synthetic agent-action requests using:

- action classification;
- evidence requirements;
- deterministic governance rules;
- explicit authority decisions;
- human-approval requirements;
- prohibited capabilities;
- reason codes;
- audit records;
- reproducible command-line scenarios;
- automated tests.

Representative authority classes are:

- **A0 - OBSERVE**
- **A1 - PROPOSE**
- **A2 - ISOLATED_EXECUTION**
- **A3 - CONTROLLED_CHANGE**

Governance outcomes are:

- `ALLOW`
- `REQUIRE_HUMAN_APPROVAL`
- `ABSTAIN`
- `BLOCK`

## Out of Scope

Version 1.0 does not include:

- an LLM;
- an autonomous coding agent;
- multi-agent orchestration;
- real production deployment;
- production credentials;
- real secrets;
- real GitHub mutation by the agent;
- Kubernetes deployment;
- cloud infrastructure integration;
- prompt-injection detection;
- cryptographic evidence provenance;
- cryptographically immutable audit storage;
- production IAM integration;
- formal verification;
- real-world attack-prevention measurement;
- claims of production readiness.

## Research Positioning

This repository contains a proposed technical-governance prototype.

It may be described as:

- a proposed deterministic technical-governance policy;
- a mechanism for separating AI capability from operational authority;
- a reference implementation for predefined DevSecOps agent-action scenarios;
- a technical-governance follow-on motivated by published DevSecOps research.

It is not:

- an established standard;
- regulator endorsed;
- independently validated;
- production ready;
- proof that autonomous AI agents are safe;
- proof that real-world attacks are prevented;
- universally optimal;
- proof of compliance with NIST, OWASP, the EU AI Act, or another framework.

## Published Policy Memo

The associated policy memo has been published on Zenodo:

**Before AI Can Merge or Deploy: Minimum Governance Controls for Autonomous Agents in DevSecOps Pipelines**

**Authors:** Yasir Siddiq and Sadaf Anwar
**Version:** 1.0
**Published:** 11 August 2026
**Publisher:** Zenodo
**License:** CC BY 4.0
**DOI:** `10.5281/zenodo.21888494`

DOI:

https://doi.org/10.5281/zenodo.21888494

Zenodo record:

https://zenodo.org/records/21888494

The policy memo proposes seven Policy-Gated Authority Controls (PGAC):

1. Authority Separation
2. Authority-Tiered Action Classification
3. Independent Evidence Gating
4. Accountable Authorization
5. Governance-Plane Protection
6. Fail-Closed Authority Resolution
7. Decision Traceability and Accountability

It also identifies two cross-cutting governance requirements:

- accountable ownership;
- safe fallback and recovery.

The policy memo is a policy and technical-governance research output.

Publication on Zenodo does not make the proposed framework an established standard, independently validated framework, or proof of production security effectiveness.

## Implementation and Reproducibility

Run the automated tests from the repository root:

    python -B -m pytest -q

Evaluate one governance scenario:

    python -B -m gov_devsecops.cli --scenario S10

Evaluate all 15 frozen scenarios:

    python -B -m gov_devsecops.cli --all

Generate JSONL audit evidence:

    python -B -m gov_devsecops.cli --all --audit audit.jsonl

A result of:

    evaluated=15 matched=15

means that the implementation produced the expected Policy v1.0 outcome for all 15 predefined synthetic scenarios.

It does **not** establish:

- real-world agent safety;
- attack-prevention effectiveness;
- adversarial robustness;
- policy optimality;
- production readiness;
- regulatory compliance.

## Reproducibility Reference

Verified implementation commit:

    90c67fc50cbfc2abb11876aa8b28d09837bb9d64

The frozen Policy v1.0 specification is located at:

    docs/policy_v1.md

The synthetic scenario corpus is located at:

    examples/scenarios.json

## Citation

If referencing the published policy memo:

Siddiq, Y., & Anwar, S. (2026). *Before AI Can Merge or Deploy: Minimum Governance Controls for Autonomous Agents in DevSecOps Pipelines* (Version 1.0). Zenodo.

https://doi.org/10.5281/zenodo.21888494

## License and Research Use

The published policy memo is distributed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** through Zenodo.

Repository code and repository-specific licensing should be interpreted according to the licensing information present in this repository.

The Zenodo memo license should not be assumed to automatically redefine licensing of repository software unless explicitly stated.
