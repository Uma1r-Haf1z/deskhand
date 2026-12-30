# Deskhand

An IT support desk that drafts answers from your own procedures and leaves the decision to a person.

Employees type or dictate a problem. Three local AI agents classify it, draft a reply from your written procedures and check that reply. An operator reads the evidence, edits the answer and approves it. Nothing is sent without that approval.

## What it does

- **Deadlines:** every request gets one from its priority (4 hours for urgent, 24 for high, 72 for normal). The inbox shows time left and has an Overdue filter.
- **Past fixes:** opening a request shows similar ones already solved, with the note that says what fixed them.
- **Evidence:** each draft lists the procedures it used. Drafts without good evidence, or about physical hazards, are blocked from approval.
- **Reliable queue:** requests wait in a background queue with retries, so a crash does not lose them.
- **Your procedures:** add, review and remove support articles, and test what a search would find.
- **Private:** the models run on your computer through Ollama, and passwords and keys in a request are removed before processing.

## Start it

You need [Docker](https://www.docker.com) and [Node.js](https://nodejs.org) 22 or newer. For the AI drafts, also install [Ollama](https://ollama.com) and run `ollama pull llama3.2:3b`; without it, Deskhand falls back to simple rules.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start.ps1
```

On macOS or Linux, run `sh scripts/start.sh`. The script creates random keys, starts everything and prints the addresses. The desk itself opens at <http://localhost:18080>.

To look around the interface without Docker, start only the desk. New requests will wait in the queue until n8n is running:

```sh
uv sync
uv run uvicorn app.main:create_app --factory --port 18080
```

## Settings

`.env.example` lists them all. The ones you are most likely to change:

| Name | Default | Purpose |
|---|---|---|
| `DESKHAND_URGENT_HOURS`, `DESKHAND_HIGH_HOURS`, `DESKHAND_NORMAL_HOURS` | 4, 24, 72 | Hours allowed per priority, counted around the clock |
| `DESKHAND_OLLAMA_MODEL` | `llama3.2:3b` | Model used for drafts |
| `DESKHAND_PORTAL_KEY` | empty | Shared key people must enter to use the desk |

## Tests

```sh
uv run pytest
node --test tests/workflow.test.mjs
```

[ARCHITECTURE.md](docs/ARCHITECTURE.md) and [DFD.md](docs/DFD.md) explain how the parts fit together.

## Credits

Deskhand is based on [RelayDesk](https://github.com/ZephyrusZorro/relaydesk) by ZephyrusZorro, used under the MIT License. The workflow, queue, search and interface come from there. Deadlines and past fixes are new.

Released under the [MIT License](LICENSE).
