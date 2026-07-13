# Interview Preparation Engine

This document outlines the mechanics of the **Interview Preparation** engine in HirePilot.

---

## Technical Concept

The Interview Engine generates role-specific interview preparation kits by finding the overlap between:
1. **Requirements**: Extracted from the target Job Description (technologies, methodologies, soft skills).
2. **Evidence**: Extracted from the candidate's **Career Knowledge Graph** (specific projects, achievements, metrics).

This ensures interview talking points are **evidence-backed** and grounded in actual history.

---

## Processing Flow

```mermaid
graph TD
    JD[Job Description Requirements] --> LLM[LLM Context Constructor]
    Graph[User Career Knowledge Graph] --> LLM
    LLM --> Prompt[System Prompt Templates]
    Prompt --> Gen[Inference: Ollama / OpenAI]
    Gen --> Pack[Interview Prep Pack]
    Pack --> Q[Behavioral STAR Questions]
    Pack --> T[Technical Troubleshooting Scenarios]
```

---

## Tailoring Strategies

### 1. Behavioral Question Generation (STAR Format)
The engine constructs prompts instructing the LLM to write questions standard in corporate interviews (e.g. "Tell me about a time you solved a complex scalability issue"). 
- For each question, the engine queries the graph for the candidate's most relevant `Evidence` nodes.
- It drafts a structured answer guide detailing:
  - **Situation**: The company and project context.
  - **Task**: The specific problem statement.
  - **Action**: The skills/tools the candidate used (e.g., *uses_skill* edge).
  - **Result**: Quantifiable outcomes and metrics extracted from the resume.

### 2. Technical Troubleshooting Scenarios
For technical engineering roles, the engine generates mock troubleshooting scenarios based on the target tech stack (e.g., "A Kubernetes cluster is returning OOMKilled errors on worker nodes").
- Prepares step-by-step resolution steps aligned with standard operating procedures.
- Cross-references the candidate's existing experience to highlight talking points they can reference during discussions.
