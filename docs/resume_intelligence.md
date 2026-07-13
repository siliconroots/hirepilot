# Resume Intelligence Engine

This document explains the technical architecture behind the **Resume Intelligence** module in HirePilot, which extracts user profiles from raw files.

---

## Processing Workflow

The pipeline is implemented in `backend/app/services/resume_parser.py`:

```mermaid
flowchart TD
    Upload[Resume Uploaded] --> Detect{Format?}
    Detect -->|PDF| PyPDF[PyPDF Text Extractor]
    Detect -->|DOCX| Docx2txt[docx2txt Extractor]
    Detect -->|Markdown / TXT| Plain[Plain Text Reader]
    PyPDF --> Clean[Text Normalizer]
    Docx2txt --> Clean
    Plain --> Clean
    Clean --> LLM{LLM Extraction}
    LLM --> Structured[Pydantic Profile DTO]
    Structured --> DB[(Save to DB)]
```

---

## 1. File Text Extraction

We support four raw file formats:
- **PDF**: Handled via `pypdf` for page-by-page text stream reconstruction.
- **DOCX**: Read via `docx2txt` to extract paragraphs, lists, and tables.
- **Markdown / TXT**: Read directly as UTF-8 encoded text streams.

Our normalizer strips control characters, formats excessive whitespace, and prepares clean, raw text input for the LLM extraction phase.

---

## 2. LLM Extraction Pipeline

Extracting unstructured resume text into a typed JSON schema is handled using structured LLM outputs:

1. **Prompt Construction**:
   - The raw resume text is wrapped in a strict system prompt.
   - Instructs the LLM to output a clean JSON object corresponding to the `ProfileSchema` schema.
   - Includes instructions to avoid making up experiences (the foundation of our **Evidence Engine**).

2. **Schema Definition**:
   - Matches the fields of our SQLAlchemy `Profile` database model (name, title, contact, list of experiences, education, and target locations).

3. **Fallback Strategy**:
   - If the local LLM fails to return a valid JSON structure, the system falls back to a deterministic regex-based backup parser to extract basic contact details and email addresses, and prompts the user to edit their profile details manually in the onboarding wizard.

---

## 3. Grounding & Confidence Scores

To maintain high-fidelity matching, the parser tags extracted skills and achievements with their origin lines. This allows the UI to display confidence tags and links directly back to the user's actual document evidence, rather than relying on abstract summaries.
