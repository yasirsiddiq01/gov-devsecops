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

Minimum deterministic prototype implemented on feature branch `policy-engine-v1`.

The prototype includes structured governance models, deterministic Policy v1.0 evaluation, JSONL audit records, a frozen 15-scenario corpus, and a reproducible CLI demonstration.

Policy Version 1.0 is defined in:

`docs/policy_v1.md`

## Scope

The planned prototype will evaluate structured synthetic agent-action requests using:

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

## Out of Scope

Version 1.0 does not require:

- an LLM;
- an autonomous coding agent;
- multi-agent orchestration;
- real production deployment;
- production credentials;
- real secrets;
- real GitHub mutation;
- Kubernetes;
- cloud infrastructure;
- prompt-injection detection;
- formal verification;
- claims of production readiness.

## Research Positioning

This repository contains a proposed technical-governance prototype.

It is not:

- an established standard;
- regulator endorsed;
- independently validated;
- production ready;
- proof that autonomous AI agents are safe;
- proof of compliance with NIST, OWASP, the EU AI Act, or another framework.

## Planned Policy Memo

The associated policy memo is planned under the working title:

**Before AI Can Merge or Deploy: Minimum Governance Controls for Autonomous Agents in DevSecOps Pipelines**

The final Zenodo DOI will be added only after the memo is actually published.
---

## Implementation and Reproducibility

The minimum prototype implements structured governance requests and decisions, deterministic policy evaluation, prohibited-capability blocking, human-approval escalation, JSONL audit records, and a frozen 15-scenario synthetic evaluation corpus.

Run the automated tests from the repository root:

`python -B -m pytest -q`

Evaluate one governance scenario:

`python -B -m gov_devsecops.cli --scenario S10`

Evaluate all 15 frozen scenarios:

`python -B -m gov_devsecops.cli --all`

Generate JSONL audit evidence:

`python -B -m gov_devsecops.cli --all --audit audit.jsonl`

A result of `evaluated=15 matched=15` means that the implementation produced the expected Policy v1.0 outcome for all 15 predefined synthetic scenarios. It does not establish real-world agent safety, attack-prevention effectiveness, or universal validity of the proposed policy.
