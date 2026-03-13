# EchoLog API Reference

Base URL: `http://localhost:8000`

Full interactive docs: `http://localhost:8000/docs` (Swagger UI)

All endpoints except `/api/auth/register` and `/api/auth/login` require a Bearer token in the `Authorization` header.

---

## Authentication

### POST /api/auth/register

Register a new user.

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "mypassword",
  "display_name": "Alice"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "display_name": "Alice"
}
```

---

### POST /api/auth/login

Login and receive a JWT token. Uses OAuth2 form data.

**Request (form-urlencoded):**
```
username=user@example.com&password=mypassword
```

**Response (200):**
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

---

## Entries

### POST /api/entries

Create a new entry. AI analysis runs async in the background.

**Request:**
```json
{
  "title": "Sprint planning 2026-03-13",
  "content": "Alice: Let's review the backlog...\nBob: ...",
  "entry_type": "meeting"
}
```

`entry_type`: `meeting` | `journal` | `note` | `voice`

**Response (201):** Full entry object (see schema below).

---

### GET /api/entries

List entries (newest first).

**Query params:** `offset`, `limit` (1–100), `entry_type`

**Response:** Array of entry objects.

---

### GET /api/entries/{id}

Get a single entry with its action items and AI insights.

---

### PUT /api/entries/{id}

Update title, content, or type. If content changes, AI re-processes.

---

### DELETE /api/entries/{id}

Permanently delete an entry and all its action items.

---

## Search

### POST /api/search

Semantic or keyword search.

**Request:**
```json
{
  "query": "feedback on the new API design",
  "limit": 10,
  "use_semantic": true
}
```

**Response:**
```json
[
  { "id": "uuid", "title": "...", "summary": "...", "score": 0.87, "created_at": "..." }
]
```

---

## Insights

### GET /api/insights/sentiment?days=30

Sentiment timeline — daily average scores.

**Response:**
```json
[
  { "date": "2026-03-10", "avg_score": 0.42, "entry_count": 3, "label": "positive" }
]
```

---

### GET /api/insights/actions?completed=false

All open (or completed) action items with parent entry context.

---

### PATCH /api/insights/actions/{id}/complete

Toggle completion status of an action item.

---

## Digest

### GET /api/digest/preview

Weekly digest summary for the current user.

**Response:**
```json
{
  "period_start": "2026-03-06",
  "period_end": "2026-03-13",
  "total_entries": 12,
  "avg_sentiment": 0.31,
  "top_topics": ["roadmap", "sprint", "design"],
  "open_actions": 7,
  "open_action_list": ["Update the API docs", "Schedule demo with client"],
  "summary": "You had 12 entries this week with an average sentiment of +0.31..."
}
```

---

## Entry Schema

```json
{
  "id": "uuid",
  "title": "string",
  "content": "string",
  "entry_type": "meeting|journal|note|voice",
  "summary": "string|null",
  "key_topics": ["string"],
  "participants": ["string"],
  "sentiment_score": 0.42,
  "sentiment_label": "very_positive|positive|neutral|negative|very_negative",
  "ai_processed": true,
  "action_items": [
    {
      "id": "uuid",
      "text": "Write unit tests for auth",
      "assignee": "Alice",
      "due_date": "2026-03-20",
      "is_completed": false
    }
  ],
  "created_at": "2026-03-13T16:40:00Z",
  "updated_at": "2026-03-13T16:40:05Z"
}
```
