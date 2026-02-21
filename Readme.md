# 🏏 T20 World Cup 2026: AI Agent Benchmarks

This repository evaluates three distinct AI architectures for real-time sports data retrieval and reasoning during the 2026 T20 World Cup.

## 🤖 Agent Workflows

### 1. Direct LLM (GPT-4o-mini)
* **Workflow:** Direct prompt-to-response using internal weights.
* **Limitation:** Strictly bound by knowledge cutoff (Oct 2023). It cannot see 2026 events.

### 2. Scoreboard Agent (RAG-Lite)
* **Workflow:** User Prompt → Query Optimization → Tavily Search → Snippet Extraction → LLM Answer.
* **Strength:** Excellent for "Dry Facts" (margins, scores, points tables).
* **Weakness:** Vulnerable to `IndexError` if search snippets are empty (e.g., rain-delayed matches).

### 3. HopScript Agent (Multi-Hop)
* **Workflow:** User Prompt → Query Optimization → **Parallel Async Scrape** → **Decompose & Clean HTML** → **Chunk Evaluation** → Narrative Synthesis.
* **Strength:** Deep reasoning. Caught the "Rain Abandonment" for NZ vs Pak where the Scoreboard failed.
* **Weakness:** Significantly higher token cost (~30x). Prone to "Historical Drift" where it scrapes old 2015/2021 archives and mistakes them for current data.

---

## 🎯 Testing Criteria

1.  **Temporal Accuracy:** Does the agent identify the 2026 context or hallucinate past World Cups (2015, 2021, 2023)?
2.  **Logic Handling:** Can the agent handle "No Result" or "Washed Out" scenarios?
3.  **Data Extraction:** Can the agent precisely identify winning margins and venues?
4.  **System Stability:** Does the agent crash on long queries or empty HTML tags?

---

## 📈 Evaluation Summary

| Metric | Direct LLM | Scoreboard | HopScript |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0/10 | 7/10 | 5/10 |
| **Recency** | ❌ None | ✅ High | ✅ High |
| **Cost / Req** | $0.00001 | $0.00004 | $0.00120 |
| **Stability** | 100% | 90% | 100% (Post-Fix) |

### **Key Findings**
* **The "Archive Trap":** HopScript is so good at scraping that it often finds historical archives (like India vs Pakistan 2015) and presents them as 2026 facts.
* **The Stability King:** The "Stabilized HopScript" with HTML decomposition and query truncation ([:400]) proved more resilient than the Scoreboard during rain-outs (ID 4).
* **Scoreboard Superiority:** For simple score retrieval, the Scoreboard agent remains the most cost-effective and accurate tool, provided the match isn't affected by rain.