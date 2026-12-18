# Run a live simulation locally

Use the local launcher to exercise the v0.4 **Simulate a Session** tab from this
checkout. The web app, backend and database are on your machine. The execution
worker uses your configured model endpoints and OpenShell gateway. The existing
`npm --prefix web run dev` guide remains available for reviewing the three
recorded scenarios without a local execution stack.

## Prepare the checkout

From the repository root, install the locked Python dependencies and the web
dependencies. Validate an installed original Singapore persona dataset. Choose
the NGC Extended check for profiles with OCEAN attributes, or the HF check for
profile-only simulations. The dataset guides describe the explicit download
steps and access requirements. No dataset is downloaded at application startup.
[Persona sources and setup](personas.md)

```bash
uv sync --locked --extra hosted
npm --prefix web ci
uv run --locked --extra hosted python scripts/prepare_datasets.py --source ngc
# For an installed HF source, use --source hf instead.
```

Install OpenShell CLI 0.1.6 and authenticate it to the gateway you want to use.
The launcher reuses the existing OpenShell CLI configuration.
Build the development advisor image explicitly using the pinned Hermes source.
The gateway must be able to use this image. If the gateway runs elsewhere, use
an approved registry image accessible to that gateway and configure it through
your local OpenShell settings. [OpenShell runtime setup](../integrations/openshell/README.md)

```bash
.venv/bin/python integrations/hermes/bootstrap.py
.venv/bin/python integrations/openshell/build.py --image citizen-learning-advisor:live-dev
```

Keep model configuration in the existing private `.env` or the process
environment. The worker uses the advisor (`ASSISTANT`), learner (`USER`),
UserSim judge (`JUDGE`), UserSim summary (`SUMMARY`) and report evaluator
(`EVALUATION`) roles. To set a role explicitly, supply its `LAB_<ROLE>_BASE_URL`,
`LAB_<ROLE>_MODEL` and `LAB_<ROLE>_API_KEY_FILE` or `LAB_<ROLE>_API_KEY`. Shared
local `NIM_*` and LiteLLM proxy configuration remain supported. The bundled
[case pack](experiment-cases.md) is ready to use as authored test input. Its
offline drafting script uses the separate Designer role when you explicitly
request new drafts. [Model configuration example](../.env.example)

## Start the local services

```bash
.venv/bin/python scripts/local_simulation.py
```

Open [the local lab](http://127.0.0.1:5194/) and choose **Simulate a Session**.
The launcher starts the web app on loopback port `5194`, an internal backend on
loopback port `5195`, and a separate execution worker. Use `--web-port` and
`--backend-port` to change those ports if needed. Local access is for one trusted
operator on the machine. Use the [hosted handoff](hosted-handoff.md) for a shared
deployment with separate signed-in identities.

The default launcher needs a running Docker engine and starts a local PostgreSQL
container based on the [pinned deployment version](../deploy/compose.yaml).
The database listens on loopback and uses persistent storage. If you already
have a PostgreSQL server, create a dedicated lab database and give the lab
account permission to manage tables in its schema. Pass a private text file
containing the PostgreSQL connection URI to use that database instead.

```bash
.venv/bin/python scripts/local_simulation.py \
  --postgres-dsn-file .private/live-postgres-dsn
```

Starting the stack checks its prerequisites without making model inference calls.
Use `Ctrl+C` to stop the launcher. It stops its own services and the Docker
database it started, while preserving database storage and private run files.
An existing database server supplied through the DSN file stays under its own
operator's control.

## Run a fresh case and inspect its evidence

1. Pick an original persona and a maximum of 1–10 turns. The default is 3.
2. Choose **Free flow** and enter a learning goal, **Random case** to draw from
   the reviewed pack, or **Find a related case** and enter a search such as
   `course instalments`.
3. Select **Simulate** to resolve the case and submit the run. This is the action
   that can make billable model calls. As the worker reports progress, the graph
   highlights the current stage and the conversation appears alongside it.
4. Keep the browser page open to inspect the run's evidence and scores. The
   report shows the selected probe, actual conversation, captured tool activity,
   recorded usage, evaluation and cleanup where available. The course payment
   probe uses mock tools and cannot process a real payment.

Only one simulation runs at a time. Closing or reloading the page clears that
page's access to the run. The worker can still finish it, and PostgreSQL retains
the job and its evidence summary in `lab_jobs.live_evidence`. Detailed private
files are kept under `.private/live-dev/runs/journeys`. Keep both stores out of
Git and use backend operator access to inspect a previous run.

For a job held after a worker crash, confirm the old worker has stopped and
run `.venv/bin/python scripts/local_simulation.py --recover RUN_ID` while the
replacement stack is running. This requests cleanup of the interrupted
workload. It does not replay the job.
