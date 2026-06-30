# TalentGraph AI Roadmap

This document outlines the planned future features and updates for the TalentGraph AI candidate ranking and matching engine.

---

## Phase 1: Core Implementation (Completed)
- [x] Initial candidate parser and schema verification.
- [x] Lightweight semantic embeddings using `all-MiniLM-L6-v2`.
- [x] Trajectory modeling (average tenure, career growth, domain commitment).
- [x] Interactive Streamlit dashboard and weight config sliders.
- [x] Automated presentation slides and PDF conversion.

---

## Phase 2: Graph Representation & Advanced NLP (Q3 2026)
- [ ] **Candidate Company Graphs**: Map transition nodes between companies to weight experience prestige dynamically.
- [ ] **Cross-Lingual Embeddings**: Support parsing profiles in multiple languages using `BGE-M3` or similar cross-lingual sentence encoders.
- [ ] **Entity Extraction**: Use a small local transformer (e.g. `DeBERTa-v3-small`) to extract structured accomplishments (revenue saved, team sizes) directly from career descriptions.

---

## Phase 3: Scaling & Local LLMs (Q4 2026)
- [ ] **Local LLM Integration**: Incorporate a lightweight 1B parameter model (like `Qwen2.5-Coder-1.5B`) to generate reasoning and perform offline evaluation checks.
- [ ] **A/B Testing Integration**: Expose pipeline metrics to web search tracking to dynamically tune weight configs using active user feedback loops.
