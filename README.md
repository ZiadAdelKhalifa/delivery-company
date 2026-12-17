# Delivery Company Operations AI Agent

An Arabic-first internal **Logistics & Delivery Operations AI Agent** built with **Pydantic AI**, **OpenRouter**, **Streamlit (RTL)**, and **HTTPX**.

The agent translates natural-language operational requests into validated **Shipping API** calls, synthesizes executive KPI reports, detects operational bottlenecks, and enforces **human-in-the-loop (HITL)** guardrails for sensitive actions (soft cancellations with mandatory reasons and draft-only follow-up messages).

---

## System Architecture

```mermaid
flowchart TD
    U[Operations Manager / Staff - Arabic NL] --> UI[Streamlit RTL Dashboard - app.py]
    UI --> AG[Pydantic AI Agent - agent.py<br/>openrouter:openai/gpt-5.4-mini]
    AG -->|Read Tools: 9| API[ShippingAPIClient - api_client.py<br/>HTTPX + X-API-Key]
    AG -->|Write Tools: 5| API
    AG -->|Safe Draft Tool: 1| HITL[Human-in-the-Loop Draft Message]
    API <--> SVC[(External Shipping REST API)]
    AG -->|Strict Structured Output| MOD[OperationsAnswer Schema - models.py]
    MOD --> UI
    UI -->|KPIs, Severity Insights, Proposed Actions & Drafts| U
```

---

## Key Features

- **Strict Structured Executive Output (`OperationsAnswer`)**: Every response is validated through Pydantic models (`KeyMetric`, `OperationalInsight` with `low`/`medium`/`high` severity, `ProposedAction`, `DraftMessage`, and `used_data_sources`) — never dumping raw JSON unless explicitly requested.
- **15 Typed Agent Tools (9 Read, 5 Write, 1 HITL Draft)**:
  - **Read & Analytics**: Management overview, filtered shipments, shipment lookup by ID, delayed shipments, returned shipments, returns log, payment summary, branch performance, and a composite **Executive Report** aggregator (`get_executive_report_data`).
  - **Shipment Management**: Create shipment, update mutable fields, change status (validated against allowed enum states), reschedule delivery date, and safe soft cancellation.
  - **Human-in-the-Loop Drafting**: `draft_follow_up_message` prepares branch/team escalation messages with `requires_human_approval=True` and never auto-sends externally.
- **Operational Safety Guardrails**:
  - Soft cancellation only (`cancel_shipment` enforces a non-empty `reason`; hard deletes are blocked by design).
  - Status allowlist enforcement (`delivered`, `in_transit`, `delayed`, `returned`, `cancelled`).
  - Missing-field protection: asks only for missing parameters before executing write tools.
- **Custom RTL Arabic Interface (`app.py`)**: Purpose-built wide Streamlit dashboard styled with Cairo & IBM Plex Sans Arabic typography, severity badges, and structured executive cards, plus an alternative Pydantic AI web UI entrypoint (`web_chat.py`).

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Agent Framework** | Pydantic AI (`Agent`, `RunContext`, typed dependency injection) |
| **LLM Routing** | OpenRouter (`openrouter:openai/gpt-5.4-mini`) |
| **Frontend UI** | Streamlit (Custom RTL CSS) & Pydantic AI Web Chat (`web_chat.py`) |
| **HTTP Client & Config** | `httpx`, `python-dotenv`, `pydantic` |

---

## Project Structure

```text
delivery-company/
├── app.py               # Custom RTL Arabic Streamlit operations dashboard
├── agent.py             # Pydantic AI agent instructions & 15 read/write/draft tools
├── api_client.py        # HTTPX client wrapper for Shipping API with X-API-Key auth
├── models.py            # Pydantic structured output schemas (OperationsAnswer, KeyMetric, etc.)
├── web_chat.py          # Alternative Pydantic AI built-in web UI entrypoint
├── test_client.py       # Manual Shipping API connectivity test script
├── test_agent.py        # Manual agent invocation test script
├── requirements.txt     # Python package dependencies
├── .env.example         # Environment configuration template
└── README.md
```

---

## Shipping API Contract

`ShippingAPIClient` authenticates via the `X-API-Key` header and integrates with the following REST endpoints (an external compatible Shipping API server must be running):

| Category | Method & Endpoint | Purpose |
| :--- | :--- | :--- |
| **System** | `GET /health` | Service health check |
| **Shipments (Read)** | `GET /shipments` | List shipments (optional `status`, `branch_name` filters) |
| **Shipments (Read)** | `GET /shipments/{shipment_id}` | Fetch single shipment details |
| **Shipments (Read)** | `GET /shipments/delayed` | Fetch delayed shipments |
| **Shipments (Read)** | `GET /shipments/returned` | Fetch returned shipments |
| **Shipments (Write)** | `POST /shipments` | Create a new shipment |
| **Shipments (Write)** | `PATCH /shipments/{shipment_id}` | Update mutable shipment fields |
| **Shipments (Write)** | `PATCH /shipments/{shipment_id}/status` | Update shipment lifecycle status |
| **Shipments (Write)** | `PATCH /shipments/{shipment_id}/schedule` | Reschedule expected delivery date |
| **Shipments (Write)** | `PATCH /shipments/{shipment_id}/cancel` | Soft-cancel shipment with mandatory reason |
| **Analytics** | `GET /returns` | Return records and refund metrics |
| **Analytics** | `GET /payments/summary` | Collected, pending, and refunded revenue summary |
| **Analytics** | `GET /branches/performance` | Per-branch delivery, delay, return, and revenue KPIs |
| **Analytics** | `GET /management/overview` | Executive company-wide operations snapshot |

---

## Quickstart

### 1. Clone the Repository

```bash
git clone https://github.com/ZiadAdelKhalifa/delivery-company.git
cd delivery-company
```

### 2. Install Dependencies

```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
SHIPPING_API_BASE_URL=http://127.0.0.1:8000
SHIPPING_API_KEY=your_shipping_api_key
```

### 4. Launch the Dashboard

```bash
streamlit run app.py
```

### Example Arabic Prompts

- *"أعطني ملخصًا تنفيذيًا عن وضع الشركة."*
- *"ما الشحنات المتأخرة وأكثر الفروع تأثرًا بالتأخير؟"*
- *"ما تفاصيل الشحنة SHP-1020؟"*
- *"جهّز رسالة متابعة للفرع بسبب التأخير."*
- *"أعد جدولة الشحنة SHP-1020 إلى 2026-12-10."*
- *"ألغِ الشحنة SHP-1020 بسبب طلب العميل."*

---

## ملخص سريع (Arabic Summary)

مساعد عمليات ذكي لشركات التوصيل مبني بـ **Pydantic AI** و **OpenRouter** و **Streamlit (RTL)**، يتيح لفريق الإدارة الاستعلام عن الشحنات والمدفوعات وأداء الفروع وتوليد تقارير تنفيذية منظمة وتنفيذ عمليات إدارة الشحنات بأمان (إلغاء آمن بسبب إلزامي + مسودات متابعة للمراجعة البشرية فقط).
