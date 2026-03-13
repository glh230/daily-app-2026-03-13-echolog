# EchoLog User Guide

## Getting Started

### 1. Create an account

Open EchoLog in your browser (`http://localhost:3000`) and click **Sign up**.
Enter your email and a password of at least 8 characters.

### 2. Create your first entry

Click **+ New Entry** in the top-right corner.

- **Title**: Give your entry a short, descriptive title (e.g. "Sprint planning — 13 Mar 2026").
- **Type**: Choose from Note, Meeting, Journal, or Voice.
- **Content**: Paste your meeting transcript or type your journal entry.

Click **Save & Analyse**. EchoLog immediately saves your entry and triggers AI processing in the background.

### 3. AI Insights

Within a few seconds (depending on entry length), the entry card will show:

- **Summary** — A 2–3 sentence overview
- **Key Topics** — The main themes discussed
- **Participants** — People mentioned in the text
- **Action Items** — Tasks extracted automatically (with assignees and due dates when detected)
- **Sentiment** — Emotional tone from 😄 Very positive to 😞 Very negative

Entries show a `⚙️ Processing…` badge while AI is running.

### 4. Semantic Search

Type any phrase into the search bar and press Enter. EchoLog uses vector similarity to find related entries — even when you don't remember exact wording. For example, searching *"feedback on the new feature"* will surface entries about user feedback and product iterations.

### 5. Mood Timeline

The sidebar shows your average daily sentiment for the past 30 days. Use this to spot patterns — is Monday always stressful? Did a project launch shift your mood?

### 6. Action Items

Open the **Actions** tab (or call `GET /api/insights/actions`) to see all open tasks across all your entries. Click the checkbox or use the API to mark them complete.

### 7. Weekly Digest

Hit the **Digest** endpoint (`GET /api/digest/preview`) to see a summary of your week:
- How many entries you wrote
- Your average mood
- Your top topics
- Open action items

Set up email digests by configuring `SMTP_*` variables in `.env`.

---

## Tips

- **Meeting recordings**: Copy-paste your transcription tool's output (e.g. Otter.ai, Google Meet transcript) and choose type **Meeting**.
- **Daily journal**: Write a quick reflection at the end of the day. EchoLog will track your sentiment over time.
- **Privacy**: All your data is stored in your own PostgreSQL instance. Nothing leaves your infrastructure unless you choose a cloud deployment.

---

## Keyboard shortcuts (planned)

| Shortcut | Action |
|---|---|
| `Ctrl+N` | New entry |
| `Ctrl+K` | Search |
| `Esc` | Close modal |
