# AR Claims AI Studio — System Architecture

## 1. High-Level System Architecture

The application follows a modular, role-driven **Streamlit** front end backed by a **LangGraph** state-machine orchestration pipeline, an **MCP** ERP tool server, a **ChromaDB** vector store for contract policy RAG, and a **SQLite** operational database.

```text
+-----------------------------------------------------------------------+
|                        STREAMLIT UI LAYER                             |
|  app.py (Session, Bootstrapping & RBAC Router)                        |
|   |-- ui/login.py             (Persona Login: AR Agent & Supplier)    |
|   |-- ui/agent_portal.py      (Upload, KPIs, Workbench, Take Action)  |
|   |-- ui/supplier_portal.py   (Monthly KPIs, Disputes & Ledger)       |
|   +-- ui/supplier_dispute.py  (Dispute Detail, AI Chat & Audit Log)   |
+-----------------------------------+-----------------------------------+
                                    |
         +--------------------------+--------------------------+
         | Claim Ingestion & Processing                        | Interactive Q&A / HITL
         v                                                     v
+----------------------------------------+      +------------------------------+
|     LANGGRAPH ORCHESTRATOR (workflow)  |      |   SUPPLIER AI ASSISTANT      |
|  State: ClaimGraphState                |      |   agents/assistant.py        |
|   1. Ingestion Agent (ingestion.py)    |      +--------------+---------------+
|   2. ERP Reconciliation Agent          |                     |
|   3A. Auto-Approve  |  3B. Policy RAG  |                     v
|   4. Justification Agent               |      +------------------------------+
|   5. Persistence Node                  |      |   DATA REPOSITORY LAYER      |
+----+-------------------------------+---+      |   db/repository.py           |
     |                               |          +--------------+---------------+
     | MCP Tools                     | Vector Query            |
     v                               v                         v
+-------------------------+  +--------------------+  +-----------------------+
|  ERP MCP SERVER         |  |  CHROMADB STORE    |  |  SQLITE DATABASE      |
|  erp_mcp_server.py      |  |  supplier_contracts|  |  db/ar_claims.db      |
|  - get_purchase_order   |  |  - OpenAI or       |  |  - claims_header      |
|  - get_goods_receipt    |  |    Default (mock)  |  |  - claim_line_items   |
|  - get_supplier_profile |  |    embeddings      |  |  - justifications      |
+-------------------------+  +--------------------+  |  - dispute_responses  |
                                                       +-----------------------+
```

---

## 2. Project Directory Structure

```text
ar_claims_resolution_agent/
├── app.py                      # Main entrypoint, session state, auto-seeding & RBAC router
├── seed_data.py                # Populates SQLite ERP/claims data, ChromaDB & sample files
├── requirements.txt            # Python dependencies
├── .env.example                # Environment configuration template
├── ui/
│   ├── login.py                # Role-based sign-in screen (Claim Agent & Supplier)
│   ├── agent_portal.py         # AR Analyst Workbench, Upload, KPIs & HITL Take Action
│   ├── supplier_portal.py      # Supplier Dashboard (Monthly/All-Time KPIs & Ledger)
│   └── supplier_dispute.py     # Dedicated Dispute Detail, Tier-1 AI Chat & Tier-2 Audit Thread
├── agents/
│   ├── schemas.py              # Pydantic schemas (CanonicalClaim, LineDiscrepancyResult)
│   ├── ingestion.py            # Multi-format parser (XML, EDI 810, PDF, PNG/OCR)
│   ├── workflow.py             # LangGraph StateGraph orchestration & dynamic LLM/embeddings
│   └── assistant.py            # Context-grounded Tier-1 Supplier AI Dispute Assistant
├── mcp_servers/
│   └── erp_mcp_server.py       # MCPServer (mcp 2.x) exposing ERP PO, GRN & Supplier tools
├── db/
│   ├── database.py             # SQLite schema initialization & connection helper
│   ├── repository.py           # Data access layer, HITL updates & two-way audit thread
│   ├── ar_claims.db            # Operational SQLite database (generated on seed/boot)
│   └── chroma_store/           # Persistent ChromaDB vector store (generated on seed/boot)
└── sample_data/                # Sample XML, EDI, and OCR invoice test files
```

---

## 3. Core Architectural Layers

### 3.1 Presentation & Role Routing Layer (`app.py` & `ui/`)
* **`app.py`**: Initializes SQLite, ChromaDB, and sample files on first run if missing, manages Streamlit session state, renders navigation, and routes authenticated sessions to either the **Claim Processing Agent** or **Supplier** experience.
* **`ui/login.py`**: Provides persona selection (`Claim Processing Agent` vs. `Supplier`), profile dropdowns, and session initialization.
* **`ui/agent_portal.py`**: Houses the **Claim Processing Agent** workspace—covering invoice upload/processing, operational KPIs, discrepancy workbench inspection, two-way claim audit replies, and human-in-the-loop (HITL) approval or rejection actions.
* **`ui/supplier_portal.py` & `ui/supplier_dispute.py`**: Separates the **Supplier Dashboard** (monthly/all-time metrics, actionable disputes, and status-filtered invoice ledger) from the dedicated **Dispute Detail Screen** (line-item variance breakdown, Tier-1 AI Dispute Assistant, and Tier-2 proof/audit thread).

### 3.2 Multi-Agent Orchestration Layer (`agents/`)
* **`agents/schemas.py`**: Defines typed Pydantic models (`CanonicalClaim`, `LineDiscrepancyResult`) so data remains structured across parsing, reconciliation, and persistence.
* **`agents/ingestion.py`**: Parses incoming **XML**, **EDI 810**, **PDF**, and image/OCR claims into a normalized `CanonicalClaim` payload.
* **`agents/workflow.py`**: Compiles a LangGraph `StateGraph` over `ClaimGraphState` containing four AI agents and two deterministic workflow nodes:
  1. **Ingestion Agent (`node_ingest`)**: Extracts structured claim fields and assigns a `claim_id`.
  2. **ERP Reconciliation Agent (`node_reconcile`)**: Calls ERP MCP tools for PO, GRN, and supplier profile data, performing a 3-way match (`SKU`, quantity, and unit price) to set `has_discrepancy`.
  3. **Conditional Routing (`route_after_reconcile`)**: Routes zero-variance claims to **Auto-Approve (`node_auto_approve`)** for Straight-Through Processing (`AUTO_APPROVED`) and discrepant claims to **Policy RAG Agent (`node_policy_rag`)**.
  4. **Policy RAG Agent (`node_policy_rag`)**: Queries ChromaDB (`supplier_contracts`) filtered by `supplier_id` to retrieve the governing contract clause.
  5. **Justification Agent (`node_generate_justification`)**: Drafts a supplier-facing adjustment explanation grounded in the retrieved contract clause and sets `DISCREPANCY_REVIEW`.
  6. **Persistence Node (`node_persist`)**: Writes headers, line items, and justifications to SQLite.
* **`agents/assistant.py`**: Powers the interactive **Tier-1 Supplier AI Assistant**, answering supplier questions grounded in the claim's line-item variances, discrepancy explanation, and governing contract clause.

### 3.3 Tooling, Retrieval & Runtime Configuration
* **`mcp_servers/erp_mcp_server.py`**: Exposes ERP lookup tools (`get_purchase_order`, `get_goods_receipt`, `get_supplier_profile`) via `MCPServer` (`mcp` 2.x) over SQLite ERP tables.
* **Dynamic LLM & Embedding Switch (`USE_MOCK_LLM` / `EMBEDDING_MODEL`)**: Reads `.env` / environment variables so `USE_MOCK_LLM=true` uses offline/mock logic and ChromaDB's built-in embeddings (`all-MiniLM-L6-v2`), while `USE_MOCK_LLM=false` (with `OPENAI_API_KEY`) switches to `ChatOpenAI` and OpenAI embeddings (`text-embedding-3-small`).

### 3.4 Persistence & Data Access Layer (`db/` & `seed_data.py`)
* **`db/database.py` & `db/repository.py`**: Encapsulate SQLite connections, queries, consistent explanation retrieval, HITL status updates, and two-way audit thread entries across:
  * `claims_header`
  * `claim_line_items`
  * `discrepancy_justifications`
  * `supplier_dispute_responses`
  * `erp_suppliers`, `erp_purchase_orders`, `erp_goods_receipts`
* **`db/chroma_store/`**: Persists supplier contract clauses in the `supplier_contracts` collection for metadata-filtered (`supplier_id`) semantic retrieval.
* **`seed_data.py`**: Populates mock ERP master data, sample claims, ChromaDB contract clauses, and sample XML/EDI/OCR test files.

---

## 4. End-to-End Execution Flows

1. **Claim Ingestion & 3-Way Reconciliation**
   * An AR agent uploads an invoice in `ui/agent_portal.py` -> `build_claims_graph()` executes `ingest` -> `reconcile` queries ERP MCP tools -> either `auto_approve` or `policy_rag` + `justify` runs -> `persist` saves the claim to SQLite.
2. **Supplier Investigation, AI Q&A & Counter-Proof**
   * A supplier views monthly KPIs in `ui/supplier_portal.py`, opens a dispute in `ui/supplier_dispute.py`, asks questions to `agents/assistant.py`, and posts rebuttals or proof attachments to `supplier_dispute_responses` (updating status to `DISPUTED_BY_SUPPLIER`).
3. **Analyst Review & Final Settlement (HITL)**
   * An AR agent reviews discrepancies and supplier audit messages in `ui/agent_portal.py`, replies on the claim audit thread if needed, and records the final approval (`APPROVED_WITH_ADJUSTMENT`) or rejection (`REJECTED`) in SQLite.