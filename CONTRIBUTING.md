# Contributing to TalentGraph AI

Thank you for your interest in contributing! This document provides guidelines for contributing code and documenting changes.

---

## 1. Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/talentgraph-ai.git
   cd talentgraph-ai
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run precomputations (optional)**:
   ```bash
   python src/embeddings/precompute.py
   ```

---

## 2. Style & Quality Guidelines

* **Code Style**: We follow standard PEP-8 style guidelines for Python.
* **Testing**: All changes should include corresponding unit tests under the `tests/` directory. Run tests locally using:
  ```bash
  python -m unittest tests/test_ranker.py
  ```
* **No Network Calls**: To comply with compute constraints, the core ranking logic must not make any external network requests. Use pre-loaded model weights or cache files instead.

---

## 3. Pull Request Process

1. Fork the repository and create a feature branch (`feature/your-feature-name`).
2. Make code edits and add tests.
3. Run the validator on a sample output to ensure your changes did not break formatting:
   ```bash
   python data/validate_submission.py submission/team_talentgraph.csv
   ```
4. Submit a Pull Request with a clear description of the modifications and verification results.
