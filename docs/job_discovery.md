# Job Discovery Engine

This document explains the technical architecture of the **AI Job Discovery** engine in HirePilot.

---

## Processing Architecture

The discovery process is run asynchronously via Celery:

```mermaid
graph TD
    Trigger[User clicks Search / Schedule runs] --> Core[JobSearchCoordinator]
    Core --> Sub1[LinkedIn Adapter Task]
    Core --> Sub2[Greenhouse Adapter Task]
    Core --> Sub3[Remotive Adapter Task]
    Core --> Sub4[Other Adapters...]
    Sub1 --> Parse[Normalize Schema]
    Sub2 --> Parse
    Sub3 --> Parse
    Sub4 --> Parse
    Parse --> Score[Match Scoring Engine]
    Score --> DB[(Save to PostgreSQL)]
```

---

## Parallel Scraper Workers

We use Celery to execute searches in parallel across all enabled adapters.
- **Concurrency**: Avoids blocking the user interface while making network requests.
- **Rate-Limiting**: Adapters are throttled to prevent IP bans or API rate limit triggers.
- **Error Isolation**: If one board adapter fails (e.g. timeout or selector changes), other tasks finish successfully.

---

## Supported Source Adapters

Adapters are implemented in `backend/app/services/job_sources/`. Supported adapters include:

1. **ATS APIs**:
   - `GreenhouseJobSource`: Queries Greenhouse public boards.
   - `LeverJobSource`: Scrapes Lever API listings.
   - `AshbyJobSource`: Reads Ashby job boards.
2. **Aggregators**:
   - `LinkedInJobSource`: Scrapes public LinkedIn listings using specific search keywords.
   - `IndeedJobSource`: Scrapes Indeed search feeds.
3. **Developer & Remote Boards**:
   - `RemotiveJobSource`, `RemoteOKJobSource`, `JobicyJobSource`, `HimalayasJobSource`.

---

## Match Scoring Engine

Every discovered job description is compared against the user's **Career Knowledge Graph** to calculate a match score (0-100%):

$$\text{Match Score} = w_1 \cdot \text{Skill Fit} + w_2 \cdot \text{Role Match} + w_3 \cdot \text{Location Fit} + w_4 \cdot \text{Salary Alignment}$$

- **Skill Fit**: Intersection of skills required vs. skills possessed in the graph.
- **Role Match**: Relevance of historical job titles to the target title.
- **Location Fit**: Checks country/city aliases and remote preference.
- **Salary Alignment**: Evaluates target salary ranges vs. the job salary boundaries.
- **Min Score Cutoff**: Roles scoring under `50%` are automatically archived to avoid cluttering the dashboard.
