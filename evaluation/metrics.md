# Evaluation Metrics Report

This document details the evaluation framework and metrics used to assess the ranking quality and search performance of **TalentGraph AI**.

---

## 1. Challenge Evaluation Metrics

The system's rankings are evaluated against hidden ground truth labels using a weighted composite of standard Information Retrieval (IR) metrics:

$$CompositeScore = 0.50 \times NDCG@10 + 0.30 \times NDCG@50 + 0.15 \times MAP + 0.05 \times P@10$$

---

## 2. Metric Explanations

### 2.1 NDCG (Normalized Discounted Cumulative Gain)
NDCG measures the usefulness (gain) of a candidate based on their position in the ranked list. Highly relevant candidates ranked lower in the list are penalized.

* **Discounted Cumulative Gain (DCG)**:
  $$DCG@K = \sum_{i=1}^{K} \frac{2^{rel_i} - 1}{\log_2(i + 1)}$$
* **Ideal DCG (IDCG)**: The DCG of the ideal permutation (candidates sorted perfectly by relevance).
  $$IDCG@K = \sum_{i=1}^{R} \frac{2^{rel_i} - 1}{\log_2(i + 1)}$$
* **NDCG**:
  $$NDCG@K = \frac{DCG@K}{IDCG@K}$$
  Our system optimizes for **NDCG@10** (weight 0.50) and **NDCG@50** (weight 0.30), prioritizing search precision in the first page of recruiter results.

### 2.2 MAP (Mean Average Precision)
MAP measures the precision of the system across all relevance levels. Average Precision (AP) for a single query (or JD matching run) is:
$$AP = \frac{\sum_{k=1}^{n} (P@k \times rel(k))}{\text{Total number of relevant candidates}}$$
Where $P@k$ is the precision at cut-off $k$, and $rel(k)$ is a binary indicator of relevance (1 if candidate is relevant, 0 otherwise).

### 2.3 Precision@10 (P@10)
Measures what fraction of the top 10 ranked candidates are classified as relevant (relevance tier $\ge$ 3 in ground truth):
$$P@10 = \frac{\text{Count of relevant candidates in top 10}}{10}$$

---

## 3. Ground Truth Alignment Strategy

To align the model's scores with these metrics, the ranking pipeline uses a two-stage retrieval. 
1. **Recall (L1 Filter)**: Disqualifies candidates with a high probability of relevance = 0 (honeypots and non-technical keyword stuffers). This maximizes precision by preventing "junk" candidates from occupying ranking slots.
2. **Precision (L2 Scorer)**: Ranks the remaining candidates using the hybrid score. This ensures that the top 10 are the most highly qualified, active, and stable candidates, directly driving NDCG@10 and P@10.
