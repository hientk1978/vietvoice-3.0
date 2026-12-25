# VietVoice 3.0 Alpha 3.14.0 – Information Architecture & Data Flow

## 1. Screen organization

The three areas use the same application shell (persistent navigation, page title/context, consistent cards, status chips, metrics, and action placement) but different workspaces:

- **Reporter Notebook:** capture form on the left, searchable/filterable evidence register on the right; record type, tags, timestamp, verification status and project linkage are visible at a glance.
- **Data Journalism:** sequential pipeline with intake and safety note first; dataset profile and quality checks second; exploration/chart third; preview and processing diary last. Destructive-looking cleaning actions are applied only to a working copy and can be exported separately.
- **Platform Administration:** operational status first, data/security policy second, role matrix and privileged-operation roadmap next. The screen deliberately labels planned controls as not implemented; it does not pretend to enforce roles.

## 2. Data flow

```text
Reporter Notebook (local capture) ──reference/copy──> AI Newsroom project sources
             ▲                                             │
             │                                             ▼
Data Journalism (CSV local) ──finding + method note──> Notebook (verify status)
                                                           │
                                                           ▼
                                                     AI Newsroom
                                                           │
                                                           ▼
                                             Media & Document Studio
                                             [clean-before-handoff gate]
                                                           │
                                      ┌────────────────────┴──────────────────┐
                                      ▼                                       ▼
                              Editorial Assistant                       VietVoice Studio
                              (editor proposal)                         (approved reading copy)

Platform Administration observes configuration and defines future access controls;
it does not currently authorize users or mutate deployment configuration.
```

## 3. Provenance and safety rules

- Keep source records distinct from derived/cleaned working copies.
- Preserve file name, dataset name, column labels, processing notes and export time where available.
- Mark Notebook records from data analysis as **needs verification** by default.
- A chart or statistic is descriptive evidence, not proof of causation.
- AI is not called by the CSV workflow; the file remains in the browser.
- No restricted, operational, classified or otherwise sensitive material may be entered into the public Render deployment.

## 4. Current implementation boundary

- Notebook records and newsroom projects use browser `localStorage`; JSON backup/restore is available for Notebook records. There is no server-side multi-device sync.
- Data Journalism supports CSV up to 5 MB in the browser. XLSX, PDF table extraction, joins, inferential statistics, geospatial analysis, AI-assisted analysis and reproducible code notebooks are future work.
- Platform Administration is a read-only status and governance-design surface. Authentication, RBAC enforcement, Owner-controlled delegation/revocation, immutable audit trail, private storage and account management are not implemented.

## 5. Acceptance path

1. Capture a note, set it to needs-verification, and search/filter it.
2. Transfer it to a Newsroom project; verify the original Notebook record remains.
3. Import a public test CSV containing quoted commas, missing cells, duplicates and numeric fields.
4. Review the data dictionary and quality checks; remove duplicates from the working copy; export the clean CSV.
5. Send a finding to Notebook; verify its status is needs-verification.
6. Open Platform Administration and confirm the screen distinguishes configured services from missing controls.
7. Confirm existing AI Newsroom, Editorial Assistant, Media Clean Gate and TTS functions still work.
