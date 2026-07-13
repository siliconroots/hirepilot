# Career Knowledge Graph

This document details the design of the **Career Knowledge Graph** module in HirePilot, which maps the relationships between skills, roles, and historical evidence.

---

## Entity-Relationship Schema

The graph is stored relational-style in PostgreSQL using the tables defined in `backend/app/models/entities.py`:

```mermaid
erDiagram
    Profile ||--o{ CareerGraphNode : owns
    CareerGraphNode ||--o{ CareerGraphEdge : source
    CareerGraphNode ||--o{ CareerGraphEdge : target
    CareerGraphNode {
        uuid id PK
        string label
        string node_type "e.g., Skill, Role, Company, Project"
        jsonb metadata "e.g., years of experience, confidence"
    }
    CareerGraphEdge {
        uuid id PK
        uuid source_node_id FK
        uuid target_node_id FK
        string relation_type "e.g., uses_skill, worked_at, was_role"
        float weight "0.0 to 1.0 confidence/strength"
    }
```

---

## Node Types

We classify career information into four main node types:

1. **`Skill`**: Specific technical tools, languages, or methodologies (e.g., `Python`, `Docker`, `Kubernetes`, `System Design`).
2. **`Role`**: Job titles and functional categories (e.g., `Backend Developer`, `Site Reliability Engineer`).
3. **`Company`**: Organisations where the candidate acquired experiences.
4. **`Evidence`**: Specific bullet points, achievements, or project links confirming the skill or role.

---

## Relationship Weights

Edges (`CareerGraphEdge`) represent connections with a floating-point `weight` parameter:
- **`uses_skill`**: Connects a `Role` or `Evidence` node to a `Skill` node. Weight increases based on frequency of occurrence in the resume.
- **`held_role`**: Connects a `Company` node to a `Role` node.
- **`proves`**: Connects an `Evidence` node to a `Skill` or `Role` node.

---

## Graph Querying & Traversals

Since the graph is stored in standard relational tables, traversal queries use SQL Common Table Expressions (CTEs):

- **Skill Extraction**: Fetches all skills transitively linked to a candidate's target job title.
- **Evidence Retrieval**: Finds the strongest `Evidence` nodes (highest edge weights) supporting a specific skill required by a new job post. This drives the **Resume Tailoring** engine.
