# System OS — Architecture Strategy

_Prepared for James Anderson · Aug 11, 2026 · Assets on hand: GitHub, AWS, HighLevel_

A phased plan to move the business OS off a single machine onto a durable spine —
private source control, cloud data & secrets, and automations that run whether or
not you're at your desk — while actually improving on the security you were
reaching for.

---

## First: the assumption driving the whole thing

**"Local files feel more secure" is a comfort property, not a security property.**

- **Claude Code reads your files either way.** Desktop or web, the agent sends file
  contents to the model to work on them. "Local" doesn't mean "nothing leaves the
  machine" — so desktop isn't buying the privacy it feels like it is.
- **Local is the _worse_ durability story.** One dead drive or ransomware hit and the
  whole OS is gone with no history. Losing your business system _is_ a security
  failure — the availability kind.
- **The remote/web sandbox is arguably more contained.** It's an isolated, ephemeral
  container that clones a fresh copy and is torn down after the session. A desktop
  agent can see your whole filesystem; the sandbox sees only the repo you hand it.

Real security comes from access control, encryption, secrets management, and
backups — none of which depend on the file sitting on your laptop.

---

## The shape of it — five layers, each with a proper home

Your "System OS" is really an agency operations platform: automations, skills,
client data, and delivery. Today those blur together on one machine. Split them by
responsibility and each gets a home built for it.

| Layer | Responsibility | Home |
|---|---|---|
| **L5 — Orchestration** | Where you and Claude do the work | Claude Code (web sandbox + desktop) |
| **L4 — Code & logic** | Skills, prompts, playbooks, GHL configs, scripts | GitHub — private repo |
| **L3 — Secrets** | HighLevel keys, tokens, credentials | AWS Secrets Manager |
| **L2 — Data & artifacts** | Lead lists, contacts, generated docs, backups | AWS S3 (DynamoDB later) |
| **L1 — Client delivery** | Pipelines, funnels, outreach clients touch | HighLevel (unchanged) |

The win: no single layer's failure takes down the others, and each can be secured,
backed up, and scaled on its own terms.

---

## Three phases, in order of leverage

Each phase stands on its own and delivers value before the next begins. Phase 1
alone resolves most of what's hurting today.

### Phase 1 — Make GitHub the source of truth (free)

Get the entire OS into one **private** repo; stop treating any laptop as the
canonical copy. Highest-leverage move by a wide margin.

- [ ] Create a private repo; commit skills, prompts, playbooks, configs, docs
- [ ] Add a `README` and a folder convention so the structure is legible
- [ ] Work from it interchangeably — web sandbox for heavy runs, desktop for quick edits
- **Result:** full history, nothing lost, one current copy everywhere

### Phase 2 — Move secrets & data to AWS

Pull credentials out of files entirely; give data an encrypted, versioned home so
backups stop being something you have to remember.

- [ ] Store GHL keys/tokens in **Secrets Manager**; reference them, never paste them
- [ ] Put lead lists, contact exports, generated docs in **S3** with versioning + encryption
- [ ] Set an S3 lifecycle rule so old artifacts age out cheaply
- **Result:** no secret in a repo or on a disk; data survives any single machine

### Phase 3 — Let automations run unattended

Move recurring work off your machine so it runs on a schedule in the cloud.

- [ ] **Lambda + EventBridge** for scheduled jobs: nightly lead enrichment, GHL syncs, contact tracing
- [ ] Scheduled/remote Claude Code sessions for agentic tasks that need judgment
- [ ] Push run logs to S3 so you can see what happened while you were away
- **Result:** the OS keeps working overnight and while you're with clients

---

## Why this is the right target — it maps onto what's hurting

| Today's pain | What retires it |
|---|---|
| **01 — Losing & syncing work** | **Phase 1.** A private git repo is the single current copy with full history. No more "which machine has the latest version." |
| **02 — Performance & crashes** | **Phase 1 + web sandbox.** Heavy agentic runs happen in an isolated cloud container, not your laptop; a crash never costs committed work. |
| **03 — Can't run unattended** | **Phase 3.** Lambda + EventBridge (and scheduled Claude runs) execute recurring jobs on a timer — no open app, no machine-on requirement. |

**On cost:** Phase 1 is free. Phase 2–3 on AWS land in the low single-digit dollars
per month at your volume — S3 storage is pennies per GB, Secrets Manager is ~$0.40
per secret, and Lambda's free tier covers far more than a handful of nightly jobs.

---

## If you only do one thing this week

Spin up the private repo and get the OS into it. Everything else — secrets, data,
unattended automation — bolts onto that spine cleanly, but nothing works well until
there's one durable, private, versioned source of truth. It's the move that walks
the walk on the security you were after in the first place.

Next concrete step: scaffold the repo structure — folder conventions for skills,
prompts, playbooks, and GHL configs, plus a secrets-handling convention so Phase 2
drops in without rework.

---

_A living document. Revise it in the repo as the platform grows._
