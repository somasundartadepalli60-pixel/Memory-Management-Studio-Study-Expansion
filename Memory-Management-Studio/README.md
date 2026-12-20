# MemLab — Memory Allocation, Virtual Memory and Garbage Collection Simulator

> **Standalone refactored edition:** Shared files required by this project are bundled locally. Original tests have been consolidated into reusable assertions and scenario manifests. This is an expansion checkpoint, not a 5,000 application LOC release.

Project 8 in the software simulation series. A self-contained, local educational web application that illustrates memory management policies without modifying the host operating system.

## Problem statement

Inefficient memory allocation, external fragmentation, excessive page faults and unreachable heap objects can cause latency and resource exhaustion. It is difficult to compare memory policies using production workloads because the relevant behavior is often hidden inside operating systems and runtimes.

## Background

Contiguous allocation places blocks in free extents, paging maps virtual pages to physical frames, and garbage collectors reclaim unreachable objects. Each policy has different placement, locality and reclamation trade-offs. MemLab visualizes these mechanisms using deterministic workloads and exposes comparable metrics.

## Features

- First fit, best fit, worst fit and next fit allocation with optional compaction.
- Configurable request sizes, memory capacity, free probability and random seeds.
- FIFO, LRU, optimal (offline benchmark) and Clock page replacement.
- Sequential, random, locality-based and explicit page reference traces.
- Dirty page writeback and eviction tracking.
- Mark-sweep, mark-compact and simplified generational garbage collection.
- Object graph reachability, roots, object age, promotion and reclamation.
- Step navigation, playback, layout visualization, time-series charts, policy comparisons.
- SQLite-backed experiment history, JSON and CSV export.
- Loopback-only web server, local session isolation, content type and request-size validation, parameterized SQL and browser security headers.

## Quick start on Windows

Extract the ZIP and open PowerShell in the extracted project directory.

```powershell
python app.py
```

Open http://127.0.0.1:8000 in the browser. Keep the terminal running while using the application; press Ctrl+C to stop it. Python 3.10+ is recommended. No third-party Python packages, API keys or internet connection are needed. The server automatically creates experiments.sqlite3 in the project directory. Access the dashboard through the URL, not by opening index.html directly.

## Example demonstrations

1. On Memory allocation, load the example and run. Step through allocations and frees, then compare policies. Enable and disable compaction to observe the available free space and fragmentation.
2. On Virtual memory, load the example trace. With three frames the FIFO, LRU and OPT policies produce 10, 9 and 7 faults respectively. Try different frame counts and see the dirty writeback count.
3. On Garbage collection, load the example and compare the three policies. Inspect dropped roots, object references and unreachable units in the heap. A minor collection conservatively keeps older objects; full collection uses all reachable roots.
4. Open Experiment history to reload a previous run, or export a result as JSON or CSV.

## Architecture

The browser renders the simulation output and submits bounded JSON configurations to the local HTTP API. engine.py provides deterministic policy simulations. app.py handles request validation, session cookies and SQLite persistence. All stored SQL values use parameterized statements. The application does not execute arbitrary code from the configuration.

- GET / — dashboard
- POST /api/run — run and save an experiment
- POST /api/compare — evaluate algorithms without saving
- GET /api/history — list up to 50 experiments for the current session
- GET /api/history/{id} — load a session-owned experiment
- DELETE /api/history/{id} — delete a session-owned experiment

## Tests and LOC

```powershell
python -m unittest discover -s tests
```

Verify the compact deterministic configuration grid if needed:

```powershell
python tools/generate_benchmarks.py
```

The generated benchmark suite tests thousands of distinct configurations across allocation, paging and garbage collection, including conservation of memory units, non-overlapping allocations, page hit/fault accounting, dirty writeback consistency, object reference integrity and scheduler-independent reproducibility. The bulk of physical source LOC is generated test cases, not independently written production functionality. See LOC_REPORT.json and TEST_REPORT.txt for measured counts and checks.

## Limitations and mitigation

| Limitation | Mitigation / extension |
| --- | --- |
| Uses abstract units, not real physical addresses or hardware timings. | Use actual profiling tools when measuring production latency. |
| OPT knows the future trace and is not an implementable online replacement policy. | Use it as a lower-bound comparison rather than a deployment choice. |
| The generational collector is simplified, with conservative retention of old objects during minor collections. | Model write barriers, remembered sets and promotion thresholds in future work. |
| No virtual address translation hardware, TLBs, swap I/O or concurrent collectors. | Extend the simulator with timing and worker models; do not interpret results as OS benchmarks. |
| Session-owned local history is not multi-user authentication. Closing the browser may expire the session cookie. | Export results for durable sharing; add proper authentication, quotas and HTTPS before any network deployment. |
| Automated backend checks do not constitute a production security audit. | Keep the service bound to loopback and review it before external deployment. |

## Publish to GitHub

Create an empty repository named Memory-Management-Studio first, then run:

```powershell
git init
git add .
git commit -m "Add memory management simulation studio"
git branch -M main
git remote add origin https://github.com/somasundartadepalli60-pixel/Memory-Management-Studio.git
git push -u origin main
```

If the remote already contains commits, integrate those changes before pushing. Never force-push just to resolve a rejected push.


## Standalone run
Run `python app.py` from this folder, then open http://127.0.0.1:8000. Run `python -m unittest discover -s tests` to verify the original regression suite.


## Experiment study workbench

Use the new **Study workbench** link on the existing dashboard, or visit
http://127.0.0.1:8000/study after running `python app.py`. The original
simulators, public endpoints and regression scenarios remain in place.

- Select a domain-specific simulation mode and load its working example.
- Edit baseline JSON or add factor levels via JSON Pointer paths.
- Use full-factorial or one-factor-at-a-time studies, with at most 48 runs.
- Evaluate objective thresholds for each run; inspect means, standard
  deviations and approximate intervals by variant and factor.
- Save versioned plans and reports in a separate SQLite file
  (`studies.sqlite3`), run saved plans, write notes and compare reports.
- Replay a run and inspect its original engine output, numeric trace metrics,
  event counts and checksum; export the plan or report as JSON or run data as CSV.
- Assess selected regression objectives against recorded metrics without rerunning.

This study layer is shared intentionally by the eight simulator projects.
Each standalone archive has exactly one copy and its own domain adapter.
The new module uses the standard library. The local session-cookie model
is not user authentication; keep the server bound to loopback. Approximate
intervals and matched-run comparisons are descriptive, not statistical proof.
Tests check the APIs and script syntax, not visual browser rendering or
production security.

The actual physical application LOC, file counts, normalized LOC and exact
six-line duplication measurement are in LOC_REPORT.json. The 5,000-line
target is not yet achieved; no filler or generated scenario data are counted
as application source.
