---
title: "Verification: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/brief.md
  - wiki/work/raw-sensor-compaction-revisited/implementation_plan.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/scripts/rc05_benchmark.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: none
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited/verification.md
tags: [feature-work, verification, raw_sensor, parquet, compaction]
---

# Verification: Raw Sensor Compaction Re-visited

## Final disposition

All 269 frozen hours through December 7 00 UTC exclusive are verified complete;
raw data remains retained. Five partial-hour rebuilds succeeded and their archive
was deleted after full receipt/output verification. Compacted-only DBT passed a
verified real-hour full build (54 models, 97 tests, two hooks). Reviewed implementation
tests pass: 79 compactor tests and 287 repository tests. Human authorizes final
temporary test-data cleanup and commits. Earlier checkpoint narratives below retain
their historical scope; this disposition supersedes their pending-work statements.
PyUtil implementation/docs committed as `22631c5` on the existing feature branch.
Operational EC2 bundles remain pinned to their tested throughput revision; this
commit does not imply an automatic remote checkout or launcher update.

Authorized temporary-data cleanup removed 81 additional objects / 32,813,898 bytes:
synthetic qualification fixtures and interrupted-test marker, EC2 serial/parallel
qualification output shards, and synthetic preflight Parquet objects. Exact inventoried
objects were conditionally deleted and absence checked. Canonical raw/compacted data,
completion receipts, verification reports and reusable operational launchers remain
retained. Cleanup audit is stored in S3 operational state outside Git. The separately
deleted five-hour archive contained 46 objects; no raw-retention policy changed.

Follow-up cleanup located four older isolated RC-03/RC-05 test prefixes outside
the temporary namespace. Their live inventories matched the retained test evidence:
75 objects / 5,982,772 bytes, including copied input samples and trial output shards.
Exact-object conditional deletion completed and all four prefixes were confirmed
empty. Combined qualification cleanup removed 156 objects / 38,796,670 bytes,
in addition to the previously deleted recovery archive. Canonical raw and compacted
data remain retained; the cleanup audit is stored separately in operational state.

## Canonical catch-up baseline and throughput revision

### Final untouched-hour continuation — completed

Recovery v5 final status and completion marker confirm all five rebuilt hours
completed with no failures in 203.42 seconds. Input 18,835 files / 1,301,830,930
bytes / 44,487,311 rows became 75 shards / 453,956,042 bytes, matching metadata
row counts. All 269 frozen hours now have reported completion across the attempts.
Human authorizes deletion of the five-hour archive after full completion verification.
Parent checked every hour's receipt against frozen source identity and the current
complete destination inventory before deleting the isolated archive. Final verification
passed for all 269 hours: 555,221 source files / 25,294,569,717 bytes compacted into
3,195 files / 8,184,439,074 bytes; reported source/output rows both 1,130,246,376.
Validation checked frozen source identities, complete per-family receipts, current
destination identities and matching reported row counts; no full payload comparison
or new raw inventory was performed. Scope ends at December 7 00 UTC exclusive.

After verification, deleted the 44 archived partial shards plus the archive manifest
and cleanup marker (46 objects), and confirmed the isolated archive prefix empty.
Final verification and archive-deletion audit records remain in the operational state
prefix, outside the deleted archive. Raw sources and canonical compacted output remain
retained. All frozen catch-up and partial-hour recovery work is complete.

Human authorizes archiving and removing the five partial-hour outputs before a
whole-hour rebuild. Serial read-only inventory identifies exactly 44 objects /
55,806,731 bytes; retained raw input for these hours totals 18,835 files. Initial
threaded local SDK inspection exited with a segmentation fault; serial inspection
completed. Archive operation verifies SHA-256 readback of each copied object before
conditional removal, rechecks absence of completion receipts and exact destination
inventory, and retains a manifest in the isolated S3 temporary prefix. Execution
completed: all 44 archive objects passed SHA-256 readback (55,806,731 bytes), all
44 original partial objects conditionally removed, and all five destination hours
confirmed empty. Raw sources unmodified. Archive manifest and cleanup completion
record were retained under the isolated S3 recovery prefix until the final authorized
archive deletion documented above.

Prepared a recovery-only wrapper around the unchanged tested v4 launcher, with a
new attempt and an exact five-hour selection check. Reuses v2 frozen inventory and
qualification, preserving all valid receipts. Shell syntax check passes; launcher
byte comparison confirms unchanged implementation. Maximum eight workers dispatches
only the five selected tasks. No implementation update is needed on EC2.
Recovery bundle published as five objects; all S3 readback bytes matched.

Retrieved v4 final status and completion marker: all 112 selected hours complete,
no failures or remaining selected tasks, twelve workers, 1,152.38 seconds (19m12s).
373,356 source files / 16,406,915,893 bytes / 701,245,514 rows became 1,483 shards /
5,136,361,256 bytes with matching metadata row counts. Rate 323.988 files/s.
Mean host CPU 8.8%, sampled peak 17.8%; observed aggregate compactor RSS peak
4,338,089,984 bytes; minimum available memory 60,347,244,544 bytes. Host network
receive mean/peak 17.48/54.73 MB/s; transmit mean/peak 7.01/21.96 MB/s.
Counters remain host-wide and sampled; DuckDB HTTP request counts unmeasured.

At the v4 checkpoint, 264 of 269 hours had completed across all attempts;
five partial hours remained (December 1 at 05 UTC, December 2 at 06 UTC,
December 3 at 18 and 21 UTC, December 4 at 21 UTC). No untouched eligible hours
remain before the exclusive December 7 00 UTC cutoff. Raw sources and partial
outputs were retained. Partial recovery and bounded live DBT qualification subsequently
passed as documented above; later-cutoff input remains a separate follow-up.

### Compacted-only DBT entry point — local acceptance

#### Bounded real completed-hour qualification — passed

Luna built the full compacted-only target against the verified December 4, 05 UTC
hour. The frozen inventory digest/catalog matched the current contract; bounded
receipt verification matched source identity and current destination inventory:
3,811 source objects / 225,597,827 bytes became 15 compacted objects / 74,967,510 bytes
across 15 present families; 11 catalog families absent. Only after verification was
the selected window asserted complete. S3 inputs were read-only; derived DuckDB,
configuration and logs stayed in isolated local temporary storage outside Git.

Parent independently read `run_results.json`: 54 successful models, 97 passing data
tests, two successful hooks; no other statuses. DBT reported elapsed time 27.57 seconds
for this bounded run, not a downstream-query performance benchmark. Full build
contained 33 table and 21 view models. Compiled scan inspection reported eight S3
references, all in the selected compacted hour with no raw or other-hour references.

Aggregate output evidence: process bronze/silver/summary 54,520 / 29,027 / 28,395;
network bronze 90,457 (62,039 TCP + 28,418 UDP), with summary totals matching silver
aggregates; file bronze 437,353 and summary 5,694; pidstat bronze/silver 2,744,618
and summary 5,117; host bronze/silver 37. Absent SELinux staging families built empty.
These are layer-specific facts, not a requirement that transformed row counts match.
Live build deliberately inherited raw input mode to exercise the Make target override.
No source changes were needed for this qualification. Accepted for this single
completed-hour scope; wider-window/full-history qualification remains unclaimed.

Parent accepts the second Luna worker's tested local slice after two review repairs:
force compacted input despite Make command-line/environment precedence, and execute
the full default build rather than only selected model chains. `make dbt-build-compacted`
and `make dbt-test-compacted` select compacted input independently of the existing
`dev` DBT profile. Make now puts project/profile options after DBT subcommands.

Full synthetic build covers process lifecycle/nullable STOP fields, TCP/UDP summaries,
file totals, host, pidstat and sparse families; assertions check compacted physical
partition types, disabled name union/Hive inference and exclusion of raw-only sentinel
rows. The fixture build runs with conflicting Make/environment raw selections to
exercise the dedicated target's override. No S3 or canonical data operation performed.
Completeness of the chosen window remains an explicit operator assertion; footer
validation and directory presence do not certify that all expected hours exist.

Worker verification: `uv run --locked --dev python -m pytest -q` — 287 passed in
48.10 seconds; focused compacted/config suite — 31 passed; Black and diff checks pass.
Parent reviewed Makefile, both READMEs and `tests/test_compacted_inputs.py`. Changes
were accepted for the later authorized commit. Full local build success is not live-data or
populated-fixture coverage of every family/model.

### Twelve-worker catch-up stopped after isolated COPY failure

Final S3 status is failed after 475.95 seconds, with 133 completed hours and one
failed hour (December 1, 05 UTC); active tasks drained after dispatch stopped.
Successful work: 91,043 files / 2,949,118,388 bytes / 219,049,549 rows into 1,366
shards / 978,575,733 bytes, matching metadata row counts. Mean host CPU 11%, peak
observed compactor RSS 3,466,436,608 bytes; minimum available memory 60.80 GB.
No memory-pressure cause established. Measured 191.286 completed files/s spans a
different small-hour mix and aborted dispatch; not a matched comparison with tune8.

The failed hour completed three families, then failed `raw_eventlogevent` during
COPY. Destination inspection found those three outputs and zero objects for the
failed or later families. Original generic error hid the underlying engine cause.
Parent copied all 31 failed-family source files through the same grouped projection
into temporary local ZSTD Parquet: 1,587 rows, 0.857 seconds, no S3 writes. This does
not reproduce the EC2/S3-output path or establish root cause. Diagnostic repair is
delegated; no retry, deletion or partial-hour acceptance has occurred.

Across all attempts: 152 completed of 269 frozen hours; 112 untouched eligible
hours / 373,356 files / 16,406,915,893 bytes; five partial hours retained separately.
Preparing fresh continuation from saved source inventory with destination/receipt
refresh and inherited successful tuning evidence, twelve workers, no raw re-inventory.
Continuation launcher tests: 53 passed in 7.589 seconds, including missing inherited
qualification rejection and assigning every pending hour to catch-up without
reserving new tuning cohorts. Existing source-inventory reuse, destination exclusion,
receipt and dispatch tests also pass. Continuation retains deployed compactor pin;
diagnostic repair proceeds separately.

COPY diagnostic worker completed parent-requested redaction repairs. Engine class
and bounded reason now propagate into JSONL; regression covers quoted multiword
credentials, address/token redaction and preserving HTTP status detail. Parent
reviewed the diff. Worker command
`PYTHONPATH=extras/raw-sensor-compact/src .venv/bin/python -m pytest extras/raw-sensor-compact/tests -q`
passes all 79 tests with PyArrow in the main environment; Ruff and diff checks pass.
Earlier worker main repository suite passed 283 tests. Changes were accepted for
the later authorized commit; v4 stays pinned to its existing throughput revision. This diagnostic
improvement cannot recover the original hidden COPY exception or establish its cause.

### Optimized eight-worker result and catch-up selection

Subsequent human direction: catch-up has not started; increase to twelve workers.
Preparing a launcher-only extension preserving v2 config, inventory, receipt settings
and completed tuning markers. Per-worker resources stay four CPU threads, 4 GB engine
memory, 4 GB spill, eight metadata lanes and sixteen async I/O threads: aggregate
ceilings 48 CPU threads / 48 GB engine memory / 48 GB spill. Twelve-worker throughput
is unmeasured; eight-worker estimates below remain measured-reference estimates.
Launcher extension passes 53 tests, including twelve-worker dispatch cap, completion
and drain. Reviewed script diff consists only of accepting twelve workers in CLI and
runtime admission. Published script/checksum as two S3 temporary objects / 112,053
bytes; all readback bytes match. Invoke the new script beside the existing v2
credential-free AWS config, using the unchanged v2 config and work directory.

Parent retrieved the final v2 eight-worker status and completion marker: 8/8 hours,
no failures, 140.29 seconds. Input 29,869 files / 1,963,239,366 bytes / 70,513,029 rows;
output 115 shards / 685,401,831 bytes / matching metadata row count. Rate 212.911
files/s and 13.994 MB/s inventoried input, versus four-worker 116.303 files/s and
6.869 MB/s: 1.83x file-normalized / 2.04x byte-normalized throughput on disjoint
cohorts. Mean host CPU 6.2%, peak observed compactor RSS 3,403,972,608 bytes,
minimum available memory 60,778,029,056 bytes. SDK operations 575; DuckDB HTTP
unmeasured. Select eight workers on the existing host; no resizing justified.

Frozen v2 catch-up scope is 246 pending eligible hours / 465,508 files /
19,387,350,567 bytes, excluding 19 successful hours (three original plus sixteen
optimized tuning hours) and four original partial-output hours. Measured eight-worker
rates imply 36.4 minutes file-normalized or 23.1 minutes byte-normalized; planning
estimate roughly 30–45 minutes with family/hour-size/dispatch uncertainty. These
estimates do not include partial-hour repair or input after the frozen cutoff.

### Optimized four-worker result — completed

Parent retrieved the v2 final status and tuning completion marker: all eight hours
completed, no failures or remaining cohort tasks, 267.57 seconds (4m28s). Input:
31,119 objects / 1,837,999,863 bytes / 66,503,970 rows. Output: 109 shards /
622,465,339 bytes / matching metadata row count. Throughput: 116.303 files/s;
545 reported SDK calls, zero SDK footer bytes; DuckDB HTTP calls unmeasured.
Mean host CPU 3.1%; peak observed compactor RSS 2,126,991,360 bytes; minimum available
memory 62,097,727,488 bytes. Sample mean host receive rate 8.24 MB/s, p95 31.17 MB/s.
This successful reduced-validation run adds eight canonical hour receipts to the
three old-version successes. Four old incomplete hours remain separate. Similar
first-wave hours finished around 125–131 seconds versus roughly 1,537 seconds in the
old run, approximately 12x faster on different inputs; no matched speedup claim.
Host resizing is not supported by this utilization. Next is the existing v2 attempt's
disjoint eight-worker cohort; no new inventory or v3 migration is needed.

The human reports the first real four-worker stage ended with exit 2 after
2,699.76 seconds: seven hours dispatched, three completed with receipts, four
deadline failures and one selected hour never dispatched. Completed hours are
December 3 UTC hours 00, 01 and 04; incomplete dispatched hours are December 2
hour 06, December 3 hours 18/21 and December 4 hour 21. December 5 hour 05 was
not dispatched. Preserve all raw data, successful receipts and partial output;
incomplete output must not be treated as a completed hour or overwritten.

- Completed work: 10,999 input files / 835,465,277 bytes / 28,447,003 rows;
  47 output shards / 307,678,873 bytes / matching reported row count.
- Completed-family SDK accounting: 33,326 operations and 33,217,311 footer bytes;
  DuckDB HTTP requests remain unmeasured. These exclude work in failed hours.
- Host mean CPU busy 0.9%; maximum observed compactor RSS 2,651,742,208 bytes;
  minimum available memory 61,920,579,584 bytes. Whole-stage completed-work rate
  is 4.074 files/s and includes time spent on incomplete hours.
- Parent inspected an earlier uploaded snapshot: serial metadata requests and
  per-file queries dominate the likely critical path; approximately file-count-
  matched WMI and registry families took 108/118 seconds despite 2.8/167.7 MB input.
  This is diagnostic correlation, not phase-attributed profiling.

Human authorized immediate throughput implementation and lighter production
validation on stable retained sources. Luna owns the PyUtil revision; parent owns
the temporary v2 launcher. Launcher changes in preparation increase per-hour/stage
bounds to 60/90 minutes, record implementation commit in receipts, and support a
local drain marker to finish active hours without dispatching new ones. No revised
remote performance result is available yet. The first local launcher run had
49 passing tests and two inventory-test errors because the concurrently edited
PyUtil checkout failed the old clean-tree fixture assumption; isolated catalog
fixtures replace that dependency. Rerunning the temporary bundle's
`python -m unittest -q test_catchup.py` passed all 51 tests, including active-hour
drain behavior. This verifies the launcher changes locally, not the in-progress
PyUtil revision or remote throughput.

First Luna return reports 68 passing compactor tests and Ruff/diff checks; broader
repository collection was blocked by missing pandas in the selected environment.
Parent did not accept that intermediate revision: requested correction of mixed-schema
partition-check UNION arity, exact metadata file identity matching, missing-output
metadata handling and demonstrated bounded metadata concurrency. The first return
set async threads equal to CPU threads and read-ahead depth two; parent requested
a less restrictive bounded I/O configuration aligned with the throughput objective.
Implementation repairs followed; no optimized live S3 result is claimed.

Parent also retrieved final old-version family reports: each of the four timed-out
hours contains ten completed-family records through `raw_process`, with no completed
network-family record. These family records are useful inspection evidence but do
not certify the entire hour or establish whether an interrupted family wrote shards.

Additional throughput-revision review: the second return passes 76 compactor tests
and implements bounded independent-cursor metadata lanes (default eight), separate
bounded async I/O and memory-aware read-ahead. Parent's read-only S3 footer probe
over 17 files, one per observed family, completed in 1.549 seconds with exact returned
URI identities. It confirmed producer root names differ and real unsigned columns
use `UINT_32`; parent requested removal of DuckDB-only root-name/annotation assumptions.
This is small metadata compatibility evidence, not full-hour throughput. Operational
probe stays outside Git. Updated launcher integration passes 51 tests again.
Parent ran `.venv/bin/python -m pytest tests -q` from PyUtil using the main
environment (pandas available): **283 passed in 49.09 seconds**. The earlier missing-
pandas collection error was specific to the standalone environment, not a repository
regression. Final producer-footer compatibility repairs were then completed.

Throughput revision accepted after producer-footer repairs: PyUtil
`f82b8ce7871e0affc9803574d80f850dae157466` committed and pushed on the existing
feature branch. Worker reports 78 compactor tests, 283 repository tests, Ruff and
diff checks passed. Parent verified all 17 sampled live source schemas and generated
projections with the repaired code; the metadata probe took 1.517 seconds before
validation. This does not establish remote full-hour speedup. Parent main-suite run
also passed 283 tests. The v2 launcher passes 51 tests; it pins this commit, eight
metadata lanes and 16 async threads per four-CPU-thread worker, retains the original
cutoff, extends hour/stage bounds to 60/90 minutes and preserves shared old receipts.
Published v2 operational bundle in the isolated S3 temporary area: five objects,
122,151 bytes, all readback bytes matched. Harness/config/results remain outside Git.

Human subsequently states historical hours are immutable and requests reuse of the
saved source inventory rather than another full raw listing. Temporary v3 adds
`inventory --reuse-from`: verifies the saved manifest and root/cutoff/schema identity,
retains source objects/digests, refreshes only destination/receipt state, and selects
fresh pending cohorts. Execution-time per-hour source checks remain. A separate
attempt avoids changing any existing v2 inventory/run state.
All 52 temporary-launcher tests pass, including a test that fails on any raw-source
LIST during reuse. Parent imported the actual saved manifest locally: 269 tasks,
unchanged source inventory digest and exclusive cutoff, zero raw listings.
Published five v3 bundle objects / 124,322 bytes; all S3 readback bytes matched.

## MILESTONE 4 closeout — 2026-12-06

### Subsequent human-operated EC2 qualification — accepted bounded RC-05 scope

The user subsequently authorized EC2 testing and ran the S3-hosted harness against
PyUtil commit `41afb9c2ebd051452ec90789b5b08cf824884e04`. Parent retrieved and
reviewed the completed `ec2-qual-20261206-a3` reports on 2026-12-06. Evidence is
retained under `<test-root>/results/ec2-qual-20261206-a3/benchmark/`; the harness
and credential-free configuration remain outside Git in `<test-root>/bundle-profile-v3/`.
This supersedes the earlier incomplete remote-scaling status below.

- Linux ARM64 EC2, 32 CPUs, approximately 62 GiB reported RAM, DuckDB 2.0.0;
  four threads, 8 GB DuckDB memory and 8 GB spill per worker. Default shared
  credentials profile used explicitly; this does not qualify instance-role writes.
- Same four closed hours, process/network/process-file/pidstat: 16 family/hour
  tasks, 629 input objects, 22,512,853 source bytes, 1,074,201 rows per experiment.
  One repetition per worker count, sequential order 1/2/4; no cache randomization,
  repeated-trial confidence interval, or representative large-volume claim.

| Processes | Validated writer wall seconds | Speedup vs serial | Output files | Output bytes |
|---|---:|---:|---:|---:|
| 1 | 298.583 | 1.00x | 16 | 10,901,567 |
| 2 | 161.804 | 1.85x | 16 | 10,864,562 |
| 4 | 80.291 | 3.72x | 16 | 10,952,241 |

All source inventories remained identical after each experiment. Separate exact
comparisons passed for all 16 tasks in both parallel modes: ordered logical types,
per-file physical schema/nullability and contract metadata, and bidirectional
`EXCEPT ALL` with no name union. Both comparisons returned zero differences;
they took 19.516 and 18.515 seconds, outside writer timings. Serial/parallel
equivalence supplements the earlier independent source-to-contract qualification.
Supervisor return code was 0. Retrieved benchmark-prefix inventory contained
21 report/manifest objects totaling 339,059 bytes. Worker reports account for
48 retained output shards totaling 32,718,370 bytes across the three modes;
this is not an all-session artifact census. Raw sources remain retained.

Preflight history: a1 resolved the instance role and read raw input, but the bucket
policy explicitly denied temporary-prefix writes; a2 used the default profile and
passed SDK/S3 access, but the harness incorrectly pointed the explicit DuckDB
profile at an empty config file. A3 supplied a credential-free default-profile
config and passed native DuckDB authentication, source reads and synthetic S3
COPY/exact readback. Disk expansion provided approximately 106 GiB free. No STS
identity check was required. Earlier timeout concerns are not reproduced here,
but these bounded runs do not certify all timeout/failure paths. The completed
report records a supervisor timeout of 54,000 seconds (15 hours), not the
45-minute limit previously described to the operator; elapsed completion is valid,
but that advertised timeout bound was not enforced by this harness version.

Historical closeout: parent final review accepted the local RC-05 timings as neutral, scoped evidence
only: one approximately 96 MiB source file, not a many-small-file workload and not a
claim about that principal compaction benefit. S3 1/2/4 scaling is genuinely
incomplete at that checkpoint; subsequent EC2 authorization and results are above. The narrow RC-07 corrections
and checks below are complete; this record is ready for parent final acceptance.

### RC-05 local synthetic size and reader measurements

- Reproducible runner: `extras/raw-sensor-compact/scripts/rc05_benchmark.py` in
  the PyUtil worktree. Retained JSON/CSV and generated Parquet fixtures are in the
  approved local OpenCode temporary directory, not either repository. DuckDB 2.0.0,
  1.2 million synthetic `raw_process_file` rows / 100,461,990 input bytes, two
  DuckDB threads, 2 GiB engine memory and spill settings, three repetitions per
  target/mode. One untimed correctness pilot for each 64/128/256 MiB writer target
  passed contract-schema validation and independent bidirectional `EXCEPT ALL`
  before timing; reader modes passed equal full-decode/checksum and grouped-query
  results before their timed runs. Writer elapsed includes production writer
  validation, but not the standalone exact oracle.
- Shard results (median; three-run range): 64 MiB target: 2 files, 100,467,279
  output bytes, 10 row groups, 1.263 s (1.260–1.274); 128 MiB: 1 file,
  100,466,754 bytes, 10 row groups, 1.241 s (1.218–1.242); 256 MiB: same output
  files/bytes/row groups, 1.236 s (1.233–1.239). Differences are too small and the
  fixture too synthetic to establish a material speedup. Retain the existing 128 MiB
  target as neutral operational default; no favorable tuning claim.
- Reader medians (full decode / grouped research query): raw+name-union
  0.393/0.0401 s; compacted+name-union 0.395/0.0398 s; compacted without name-union
  0.395/0.0405 s. Effectively neutral for this synthetic single-family shape, not
  evidence of broad reader performance. Same-process repeated reads; cold OS/DuckDB
  cache was not controlled. The fixture uses one raw Parquet source file; it does not
  exercise many-small-file input enumeration/overhead, so it cannot establish the
  principal expected compaction speed benefit. Treat that as an unmeasured performance
  follow-up, not grounds for another run under this task.
- A 250,000-row Parquet probe in DuckDB 2.0.0 showed identical default and explicit
  `ROW_GROUP_SIZE 122880` groups `[122880, 122880, 4240]`. No separate row-group
  override is warranted or added.
- The final benchmark output root totals **1,308,068,600 bytes**, including raw
  source, shard pilots and timed outputs, row-group probes and local spill directory.
  Source is about 95.8 MiB; that run's artifacts about 1.22 GiB. Across all five
  benchmark fixture roots used (including smoke and two preliminary diagnostic
  runs), retained local fixture bytes total **3,326,423,588 bytes**; JSON/CSV reports
  add under 100 KiB. No broad artifact cleanup was performed. Runner
  reported 29.072 seconds compute and 2,545,188,864 bytes process-cumulative peak
  RSS. All are within local bounds (1 GiB source, 8 GiB artifacts, 15 minutes). The
  runner permits at most three repetitions and 5 million rows and enforces compute
  and artifact limits.

### RC-05 bounded S3 scaling: incomplete/inconclusive

- Used the same four already-qualified disjoint family/hour tasks: network,
  process, process-file and pidstat at 2026-11-25 21:00 UTC. Sources were read-only;
  discovery was not broadened. Each invocation used DuckDB threads=1, 512 MiB engine
  memory, 1 GiB spill, 256 KiB shard target, 100-file / 4 MiB input and 4 MiB output
  bounds, at most 16 LIST pages / 300 boto SDK operations / 10 minutes per task.
- One worker process completed pidstat (12 files, 341,108 input bytes, 175,597 rows;
  1 output / 153,138 bytes / 18.450 s) and process (59 files, 453,808 bytes, 2,028
  rows; 1 output / 83,716 bytes / 70.884 s), then network failed during inventory at
  88.828 s with report `stage=inventory`, `error_type=AwsCredentialResolutionError`,
  `s3_access_denied=false`. This classification is emitted by CLI credential-word
  matching. The retained report does not include the underlying exception, SDK
  resolver message, DuckDB secret-creation diagnostic, or HTTP/network cause.
  Precise origin (SDK resolution vs DuckDB secret setup vs query/network) is therefore
  **undetermined**. The route contains no STS call; retained evidence neither makes
  STS causal nor establishes an upstream provider cause. Process-file was not run.
- Two independent processes were assigned process+network and process-file+pidstat.
  The first completed process only (59 files, 453,808 bytes, 2,028 rows; 1 output /
  83,716 bytes / 66.811 s); its sibling timed out before a completion report. The
  second completed pidstat (12 files, 341,108 bytes, 175,597 rows; 1 output /
  153,138 bytes / 17.998 s) and process-file (36 files, 1,509,339 bytes, 36,366
  rows; 1 output / 666,307 bytes / 45.699 s). The other 2-worker CLI command
  produced no retained JSONL report and the harness returned exit 143 / timeout after
  120 seconds; task stage/type and cause are unavailable. This is a harness timeout,
  not evidence of a DuckDB task timeout, SDK failure, network error or rollback cause.
  No 4-worker run or retry was attempted. No rollback was issued; no retained evidence
  identifies any rollback action or cause.
- The fresh isolated scaling root retains **5 output objects / 1,140,015 bytes**:
  two under the 1-worker root and three under the 2-worker root. These are additional
  derived copies of the same selected input, not a full matched worker-count result.
  Because the output sets differ, access failed, and a 2-process sibling timed out,
  no throughput scaling conclusion is supported. Mark result inconclusive/incomplete;
  do not retry or clean up without separate authorization. No claim of a complete
  under-20-minute end-to-end comparison is made. Scaling/auth stability remains an
  operational follow-up; this does not alter earlier scoped correctness acceptance.
  Parent directed no remote retry or benchmark expansion.

#### Retained artifact inventory (existing reports only)

- Prior repair suffix `rc03-repair-20261206T010000Z/`: 8 objects / 2,083,093 bytes,
  from the previously recorded inventory.
- RC-05 suffix `rc05-perf-20261206T163000Z/workers-1/`: 2 objects / 236,854 bytes;
  suffix `.../workers-2/`: 3 objects / 903,161 bytes. Combined scaling suffix total:
  5 objects / 1,140,015 bytes, from the retained report and already obtained listing;
  no new listing was made.
- Earlier synthetic transport round-trip: 29 objects / 74,252 bytes in its authorized
  temporary prefix. The contemporaneous record does not retain a sanitized suffix;
  exact bucket/account location is intentionally not included here.
- Aggregate of these three known inventory entries only: **42 objects / 3,297,360
  bytes**. It is not a total across all sessions/prefixes because the synthetic
  round-trip suffix and complete inventories of other exploratory/direct-writer
  artifacts are unavailable in the reviewed retained reports.
- These are known counts, not a total across all sessions/prefixes. Other exploratory
  and earlier direct-writer artifacts have no complete inventory in the retained
  reports reviewed. Preserve all known artifacts; no cleanup or relisting was done.

### RC-07 implementation closeout checks

- Removed two dead S3 credential-probe wrappers after consolidation. Added regression
  coverage for credential-chain setup fallback and denial classification; clarified
  failure-stage reporting for planning versus local copy/readback and S3 stages.
  Fixed RC-05 reader fixture selection to preserve the full sorted 128 MiB output
  shard list. A targeted two-shard reader regression checks all 32 rows across all
  three modes, and verifies dropping one shard fails the pre-timing semantic gate.
  The previous standalone suite was **69 passed**; after this narrow correction the
  targeted regression passed. No broad benchmark was rerun. Final focused commands:
  `uv run --locked pytest tests/test_local_compaction_v1.py::test_benchmark_reader_uses_all_compacted_shards -q`
  — **1 passed**; standalone Ruff format/check passed; root generated catalog
  `--check` and both repositories' `git diff --check` passed.
- PyUtil checks before the final narrow benchmark/test correction: full project suite
  **283 passed**. After it: standalone Ruff format/check and targeted regression pass;
  generated catalog `--check` and `git diff --check` pass. An initial generated
  catalog check from the standalone project directory used the wrong relative path;
  the correct root-project command passed. No sensor .NET source or private
  environment file was changed.
- Read-only package/import/config scan found DuckDB pinned to 2.0.0 in active PyUtil
  manifests and compactor; DBT adapter constrained to `>=1.9,<1.10`. No active DBT
  coordination/entity hooks or legacy command flags were found. Analytics app
  DuckDB migrations remain separate follow-up items in the inventory below.
- Full worktree counts are intentionally not reported as newly authored change
  totals because both branches contain extensive prior/uncommitted work and removals.
  For transparent closeout, the current whole-worktree numstat plus untracked-line
  inventory is PyUtil: source +724/-21,856 tracked and +2,311 untracked (estimated
  net −18,821); tests +568/-25,611 and +2,266 untracked (net −22,777); docs
  +175/-2,049 (net −1,874); lockfiles +102/-890 (net −788); config/build/other
  +36/-63. Aggregate estimated net is −44,287 lines across the full pre-existing
  worktree, not the MILESTONE 4 delta. Analytics wiki: tracked +213/-153 plus 2,657
  untracked lines, estimated net +2,717; these too include prior branch content.
  No commit, push, deployment, deletion, or cleanup was made.

## MILESTONE 2 local implementation — 2026-12-05

PyUtil changes remain uncommitted on `feature/raw-sensor-compaction-revisited`.
No canonical raw/compacted objects, external sensor data, deployment, commit or
push was used. Human authorization was given for synthetic writes beneath a unique,
temporary prefix; only generated fixtures and fixed-contract outputs were stored
there. This does not upgrade RC-01/02 into historical producer certification.

- Main PyUtil: `uv run --locked --dev python -m pytest -q` — **283 passed**.
- Standalone compactor after S3-route removal: from `extras/raw-sensor-compact`,
  `uv run --locked pytest -q` — **38 passed**.
- Focused DBT and offline config/access regressions:
  `uv run --locked --dev python -m pytest tests/test_compacted_inputs.py
  tests/test_dbt_config_contract.py -q` — **27 passed**. Real builds exercised both
  selected modes from synthetic raw and generated fixed-contract fixtures, a raw
  sentinel proving no input mixing, flat TCP/UDP `protoPK` values, retained source,
  operator-asserted empty-window typed relations, selected zero-row shard builds,
  malformed/out-of-window isolation, selected-file contract/schema/unknown-route
  rejection, invalid input-mode/root-overlap rejection and local CLI range validation.
- Writer regressions fault-inject a later-shard OPTIONAL and aggregate-count failure;
  source/output structured variant counts are compared. `EXPLAIN ANALYZE` confirms
  payload validation is a streaming aggregate over a Parquet table scan.
- Generated DBT contract artifact `--check`, DBT parse, Ruff format/check and
  `git diff --check` pass. Root-project `uv run` can resolve an unprovisioned
  Python 3.14 environment; verified project commands use the locked dev group.
- Main suite's standalone project invocation from repository root failed collection
  because `uv` selected the root environment; rerun from `extras/raw-sensor-compact`
  passed all 38 tests.
- Explicit temporary-prefix S3 experiment (historical, not accepted RC-03 writer
  qualification): confirmed absent and disjoint from
  configured raw/canonical roots before first write. Synthetic input was **12
  objects / 3,876 bytes**. Two independent worker processes compacted disjoint
  ranges (hours 00–01 and 02–03); a separate serial run covered 00–03. Uploaded
  outputs were downloaded and read with `hive_partitioning=false,
  union_by_name=false`; footer contract identity/digest and OPTIONAL payload
  fields passed, and worker combined multisets equaled serial (6 rows per worker,
  12 serial). Raw synthetic objects' key/size/ETag inventory remained unchanged.
  A synthetic interrupted-output sentinel remained unchanged on skip-existing
  retry. This tested S3 transport round-trip plus local writer outputs, not the
  direct-S3 production writer or historical producer files. Parent review rejected
  this evidence as sufficient RC-03 qualification; do not repeat that claim.
- Retained test artifact inventory: **29 objects / 74,252 bytes** under the
  authorized temporary prefix; no cleanup was performed. Exact location is
  reported to the parent in session feedback; persistent documentation uses only
  the sanitized synthetic-relative location and does not record bucket identity.
- `dbt parse` passes with `WINTAP_DBT_INPUT_MODE=raw` and `compacted`; adapter
  reports DuckDB 1.9.6 while the Python engine is pinned to DuckDB 2.0.0.
- Import/config scan across active PyUtil source, tests, DBT and Make found no
  coordinator/entity runtime references or removed environment flags.
- Compactor physical package is now 5 Python modules / 889 lines (previously
  21 modules / 9,211 lines): **16 modules and 8,322 lines removed**, with the
  compact fixed-contract implementation added. Removed coordinator package had
  25 modules / 12,558 lines; the retired top-level coordination tests and related
  entity/verification tests were removed with their integration. Across the branch
  then-current diff count omitted untracked files. Current complete worktree
  accounting includes 2,187 lines in eight new files; tracked diff is 1,233 added /
  50,477 removed, so the complete count is **3,420 added / 50,477 removed, net
  −47,057 lines**. This includes prior in-branch work, docs and lockfiles, not a
  pure source-only delta.

The former `tests/test_dbt_source_validation.py` local-configuration coverage was
replaced in `tests/test_dbt_config_contract.py`; deleted coordination/entity tests
remain retired. RC-03 now has a restored narrow direct-S3 route and focused local
transport/CLI tests; bounded real-input direct-S3 qualification now covers four
representative family/hour tasks. Parent accepted RC-03 for that tested scope; it is
not universal family/history certification.
`Pipfile.lock` remains unchanged and stale (DuckDB 0.10.1 while Pipfile pins 2.0.0);
the legacy Pipenv workflow is documented as retired. Active `pyproject.toml` and
`uv.lock` remain the supported main environment.

Removed active functionality and matching coverage includes deletion/reconciliation,
retries/checkpoint repair/completion evidence, process
entity authority/store/replay, processing metrics, coordinator/ledger/supervisor,
and their CLI, DBT hooks/models, Make route and test suites. Ordinary raw process
ancestry and independent SELinux analytics remain. Analytics application pins were
not changed. Parent accepts RC-03 for tested scope; RC-05 local measurements are
  recorded above with S3 scaling incomplete/inconclusive. RC-07 corrections are
  complete and ready for parent final acceptance. This is implementation evidence
  only.

## Test Commands

At planning kickoff, no compactor tests or S3 operations were run. Local synthetic
qualification and a separately authorized bounded synthetic S3 round-trip are
recorded here as historical evidence only, not RC-03 writer qualification. No
canonical dataset objects have been written or deleted. Existing isolated-prefix
artifacts are preserved; no cleanup was run.

### RC-03 direct-S3 reimplementation — accepted for tested scope

Parent acceptance (2026-12-06): **RC-03 accepted for tested scope** — bounded
representative direct fixed-hour process/network/file/pidstat fidelity, canonical
TCP/UDP, independent fixed-contract comparisons, selected DBT network reader check,
and earlier two-hour pidstat independent workers. Not universal family/history
certification and not a hard network deadline. The operational limitations below
remain part of the accepted scope; they are not open acceptance gates.

- Restored a minimal direct-S3 CLI route on DuckDB 2.0.0 with boto3's existing
  credential/profile chain; there is no STS identity preflight or AssumeRole flow.
  DuckDB receives the resolved credentials/token only in an in-memory secret if its
  credential-chain setup or read fails with a credential-resolution error. Resolved
  credentials are installed once per task and never written to logs/reports; access
  denial is not an authentication fallback condition.
- Source network inventory now explicitly permits only
  `protoPK=tcp|udp/<file>.parquet`; other family and all destination inventories
  remain flat. The direct route has focused TCP+UDP inventory→projection→COPY→output
  validation coverage, and the bounded real-input network run below confirms both
  physical TCP and UDP are retained.
- Request/resource reporting distinguishes boto3 from DuckDB httpfs: `boto_s3_operations`
  and `boto_footer_bytes` count SDK operations and SDK ranged-footer bytes only.
  They exclude httpfs HEAD/GET/PUT/multipart operations, retries, and traffic.
  `source_object_bytes` is an inventory sum, not measured transfer volume. Input
  inventory object/byte limits are pre-COPY; output object/file/stored-byte caps
  are post-COPY acceptance checks and cannot bound transfer. DuckDB query interrupt
  and HTTP timeouts are bounded settings, not a hard process/network deadline; an
  in-flight HTTP operation may outlast interruption. Memory/spill are DuckDB limits.
- `httpfs` is loaded from the prepared environment, with extension installation
  attempted only if LOAD fails. This avoids a repeated INSTALL for every hour.
  Success/skip/empty/failure JSONL records now include per-task identity, stage and
  elapsed time in local and S3 modes; report paths are ordinary local paths outside
  local source/destination trees.
- The first profile-based AWS CLI `list` used for setup returned only local
  credential/profile configuration; it was not an S3 request and does not establish
  bucket access. Earlier STS identity probing is not repeated. No S3 permission
  denial has been observed in this resumed work.
- S3 SDK failures are separated into permission denial, request/API parameter
  rejection, and generic transport errors. No private AWS configuration was changed.
- First bounded direct-S3 writer task completed against an authorized isolated
  temporary destination, selected raw source, `pidstat` hour
  `2026-11-25T19:00Z`–`20:00Z`: 6 files / 170,425 input bytes / 87,121 rows;
  output 1 shard / 78,544 bytes / 87,121 rows; 18,995 bounded footer bytes and 20
  counted S3 requests. DuckDB source/output row, non-NULL/payload aggregates,
  fixed output schema, OPTIONAL annotations, and contract footer identity passed.
  Raw source key/size/ETag inventory was rechecked and unchanged. The isolated
  output object is retained; no cleanup was performed. This is a first narrow
  live-writer check, not complete RC-03 disjoint-worker or failure qualification.
- Both direct COPY tasks used fresh absent destinations within the date-scoped
  temporary test area: the first narrow worker root and an independent serial root.
  The earlier isolated run at `rc03-run-unique-20261205T2310Z` was only listed for
  preservation; no object within that run was modified or removed.
- A separate serial-path rerun initially exposed an unsupported DuckDB metadata
  column (`file_offset`); the report query was corrected to DuckDB 2.0.0's actual
  `parquet_file_metadata` schema. Its fresh output completed successfully: same
  87,121 rows, one shard / 79,340 bytes. A bounded DuckDB `EXCEPT ALL` comparison
  between the independent parallel-route output and serial-route output returned
  zero rows in both directions. The initial failed-run report had no cleanup flag
  because failure occurred before COPY; no derived output from that attempt existed.
- A second live isolated task used the adjacent `pidstat` hour 20:00–21:00Z from the
  same date-scoped raw input: 12 files / 322,032 bytes / 173,433 source rows; output
  2 shards / 130,967 bytes / 173,433 rows; 37,990 footer bytes and 32 boto S3
  requests. It completed within the 900-second task bound. This exercises another
  hour and target-size shard split; output is retained, raw remains untouched.
- Two independent local processes then compacted disjoint ranges on fresh output
  roots: worker 0 handled hour 19 (6 files / 170,425 bytes / 87,121 rows; 1 shard /
  79,577 bytes; 25 boto requests), while worker 1 handled hour 20 (12 files /
  322,032 bytes / 173,433 rows; 2 shards / 130,967 bytes; 32 boto requests).
  Each completed its own source/footer/count validation and raw retained checks;
  both output prefixes remain in the temporary test area. A DuckDB 2.0.0 bounded
  bidirectional `EXCEPT ALL` comparison of worker-0 hour-19 output with an
  independent serial hour-19 output returned zero rows both ways. This validates a
  disjoint two-process single-hour partition, not the full multi-hour/multi-family
  production workload or RC-05 performance.
- At the start of this review iteration, focused S3/CLI and local compactor/schema
  tests had **59 passed**; Ruff,
  compileall, CLI help and `git diff --check` pass. Added regressions cover bounds,
  destination-prefix checks, conditional source HEAD identity, failure reporting,
  sanitized JSONL, and preserving concrete post-COPY inventory errors.
- A read-only review found that post-COPY inventory exceptions were being masked as
  an output-budget failure; that broad catch was removed. Fresh direct-S3 workers
  then attempted disjoint `pidstat` hours 21 and 22 concurrently. Both COPYs wrote
  two shards but their tasks failed during LIST-page budget exhaustion in output
  validation. Their reports correctly mark `manual_cleanup_required=true`; the
  failed objects were retained and were not retried or modified. Read-only bounded
  LIST and DuckDB checks confirmed hour 21 output is 2 shards / 162,963 bytes /
  175,597 rows and hour 22 is 2 shards / 199,155 bytes / 180,010 rows. The actual
  failure was a request/page budget cap, not output byte overrun; code now leaves
  post-COPY inventory exceptions unmasked.
- A fresh serial run covered the same two hours with the same source/file/byte,
  output and wall-clock bounds, but 64 list pages / 512 boto requests per hour.
  Hour 21: 12 files / 341,108 input bytes / 175,597 rows; 2 shards / 162,387 bytes;
  37,997 footer bytes / 55 boto requests. Hour 22: 12 files / 389,672 input bytes /
  180,010 rows; 2 shards / 192,323 bytes; 38,019 footer bytes / 55 requests. Both
  completed within 900 seconds. DuckDB 2.0.0 `EXCEPT ALL` in both directions
  returned zero differences for each worker-hour vs its serial counterpart, with
  `hive_partitioning=false` and `union_by_name=false`. The serial output is retained.
- After removing the redundant whole-hour LIST recheck that previously ran once per
  source file, a fresh hour-21 direct-S3 task completed under the original tighter
  16-page / 128-request caps: 12 files / 341,108 input bytes / 175,597 rows; 2
  output shards / 162,611 bytes; 37,997 footer bytes / 43 boto requests; 29.890s.
  Its source inventory remained 12 objects / 341,108 bytes, and a second bounded
  DuckDB 2.0.0 `EXCEPT ALL` comparison against the serial hour-21 output returned
  zero rows in both directions. This confirms the page-cap failure was addressed
  for this representative task; no claim is made for larger hours or fan-out.
- A second concurrent two-process run on fresh roots then completed both disjoint
  hours under the original 16-page / 128-request caps after the redundant per-input
  LIST was removed. Worker 4 hour 21: 12 files / 341,108 bytes / 175,597 rows; 2
  shards / 162,387 bytes; 37,997 footer bytes / 43 boto requests / 32.321s. Worker 5
  hour 22: 12 files / 389,672 bytes / 180,010 rows; 2 shards / 198,228 bytes; 38,019
  footer bytes / 43 boto requests / 31.628s. Read-only raw inventories retained
  their 12 keys, sizes, ETags and modification times. DuckDB 2.0.0 `EXCEPT ALL`
  comparisons against the serial outputs returned zero differences both ways for
  each hour with Hive partitioning and name union disabled. This passes the bounded
  disjoint-worker/serial comparison on these two representative hours; parent later
  accepted RC-03 for the explicitly recorded tested scope, not universal certification.
   Failed and successful outputs all remain retained; no cleanup occurred.
- Parent review identified a blocking network-path inventory defect: the S3 enumerator
  rejected all nested keys before protocol grouping. The repair allows only the
  documented `protoPK=tcp|udp/<leaf>.parquet` shape for `raw_process_conn_incr`;
  malformed protocols, non-Parquet leaves, marker objects, and nested paths fail.
  A stubbed local-DuckDB/S3 transport-shim end-to-end regression exercises mixed TCP
  and UDP from hourly inventory through projection, COPY, and output readback,
  including preserved physical protocol. This is a route test, not real S3 network
  family qualification.
- Empty-source/output validation now coalesces aggregate hash sums to zero, and
  per-shard aggregation treats SQL NULL SUM as zero without changing payload NULL
  counting/hash input semantics. Added all-empty and mixed empty/populated Parquet
  shard tests. Removed unused per-file payload signature probes; schema, footer,
  partition, inventory, aggregate, and variant checks remain.
- Auth setup fallback now covers credential-provider failure while creating the
  in-memory secret, credentials resolve once per task and the resolved secret is not
  recreated per source file. Fallback is only for narrowly classified credential
  errors; permission denial is excluded. Tests assert no STS/AssumeRole call route
  and sanitized failure text.
- CLI now emits per-task success/empty/skip and failure JSONL records in local and
  S3 modes, with family/day/hour/stage and task-scoped elapsed time. Permission
  denial classification precedes generic credential wording. The `/tmp` report-path
  prohibition is removed. S3-only limits are explicitly rejected if supplied in
  local mode (the CLI defaults these options only for S3).
- Resource names/report fields now state SDK scope accurately. `boto_s3_operations`
  and `boto_footer_bytes` do not count DuckDB httpfs traffic. Output stored bytes and
  file/object caps are post-COPY acceptance checks, not hard write caps. httpfs is
  loaded before falling back to INSTALL. A true hard deadline for an in-flight S3
  HTTP operation is not established; it remains a documented limitation.
- A post-repair bounded S3 qualification used fresh absent destinations under
  a fresh authorized isolated prefix, all sourced from one bounded raw hour,
  `2026-11-25T21:00Z`–`22:00Z`. Each was one
  task, with configured file/byte/footer/page/request/task-time budgets and a 256 KiB
  target except pidstat's 64 KiB target:
  - Network: 72 files / 2,389,438 inventoried bytes / 50,274 rows; output 1 shard /
    1,139,189 bytes / 50,274 rows. Protocol variants: TCP/tcp 26,380 and UDP/udp
    23,894. `boto_footer_bytes=269222`, `boto_s3_operations=223`.
  - Process: 59 files / 453,808 bytes / 2,028 rows; output 1 shard / 84,101 bytes /
    2,028 rows. Start 992, Stop 546, Refresh 490. Footer bytes 200,437; boto
    operations 184.
  - Process-file: 36 files / 1,509,339 bytes / 36,366 rows; output 1 shard /
    672,371 bytes / 36,366 rows. Footer bytes 74,298; boto operations 115.
  - pidstat: 12 files / 341,108 bytes / 175,597 rows; output 2 shards / 161,960
    bytes / 175,597 rows. Footer bytes 37,997; boto operations 43.
  These are representative route/data checks, not a full matrix of all bounded-input,
  malformed-schema, empty/skip/failure and concurrency cases. The selected canonical
  raw inputs were read only. Three additional small raw sample copies for the nested
  layout reader check were placed in the same authorized test prefix and are retained.
- Independent fixed-producer-contract comparisons were run for all four outputs using
  `tests/catalog_oracle_v1.py` (not the writer catalog) to build the expected ordered
  schemas and cast/missing-as-typed-NULL projection. Each output schema matched the
  independent oracle exactly. Bidirectional DuckDB 2.0.0 `EXCEPT ALL` returned zero
  rows for source-projection minus output and output minus source-projection for each
  family: network 50,274 rows, process 2,028, process-file 36,366, pidstat 175,597.
  This is stronger than the previous serial/concurrent agreement and applies only to
  these selected representative hours.
- Selected-window Analytics reader check: DuckDB 2.0.0 / DBT compacted mode ran
  `dbt build --select stg_raw_process_conn_incr` against the retained isolated network
  output at day 20261125/hour 21, with the database/target/log paths under the approved
  local OpenCode temporary directory. Fixed-catalog preflight and the view plus all
  six selected tests passed (PASS=9 total including hooks, WARN=0, ERROR=0). This
  establishes the selected bronze network read only, not a full DBT build or all
  compacted-reader models.
- The authorized repair prefix currently contains 8 retained objects totaling
  2,083,093 bytes: five compacted shards totaling 2,057,621 bytes and three small raw
  sample copies (25,472 bytes) used for the network nested-layout reader check. The
  network compacted root was used for the selected DBT read. No output or test artifact
  was deleted or retried in place. The four per-task reports
  total 565 boto3 operations and 581,954 ranged-footer bytes; these numbers expressly
  exclude DuckDB httpfs operations/traffic and are not transfer-volume totals.
- Timeout regression now executes a bounded local DuckDB COPY under interruption:
  it reported timeout, left no Parquet file, the connection remained usable, and no
  file appeared after waiting. This does not demonstrate a hard cutoff for in-flight
  S3/httpfs operations. DuckDB interruption, HTTP timeout/retry settings, and task
  checks remain best-effort bounds around those operations.
 - Repair-iteration full standalone regression: **68 passed**; Ruff, compileall, CLI
  help and both repositories' `git diff --check` pass. The prior extension install
  timing concern was addressed by LOAD-first/INSTALL-on-failure, but install fallback
  timing was not separately measured. Parent acceptance covers the tested RC-03
  scope only; broader resource, source-mutation, failure/post-COPY artifact handling,
  additional families/hours and a hard network deadline remain uncertified.

## Manual Checks

- Confirmed starting branch was `feature/implement-sensor-fixes-and-cleanup-test-code`.
- Created `feature/raw-sensor-compaction-revisited` from that current branch.
- Read prior compaction brief, interview decisions, fixed-hour ADR, implementation
  plan, historical verification, and Analytics index/log context.
- Initial read-only design work changed no sibling application code. During the
  authorized implementation milestone, only Analytics wiki feature artifacts were
  updated; Analytics application sources and .NET sensor dependencies were not
  changed.
- Captured human decisions in [[wiki/work/raw-sensor-compaction-revisited/interview]].

## RC-01/02 DuckDB 2.0.0 milestone — 2026-12-05

### Parent review and bounded repair iteration

Parent review did not accept RC-01/02 based on the initial 21 focused v1 tests and
prior 721/2 standalone-suite total (which included existing subsystem tests). The
review requested repairs to nested-footer handling, complete source-hour identity
rechecks, independent catalog/value oracles, schema-grouped file lists, partition
canonicalization, range validation, and production-vs-test fidelity validation.
This iteration remained on the same branch and DuckDB 2.0.0 runtime; the legacy
main coordinator suite was not rerun.

### Scope and dependency decision

Human direction supersedes the earlier design target of qualifying downstream
reads on DuckDB 1.5.6: the Python compactor and downstream Python/DBT analytics
must use DuckDB 2.x. PyUtil's main environment and standalone compactor now pin
DuckDB **2.0.0** as a concrete reproducible baseline. Main PyUtil's
`requires-python` is raised from `>=3.10,<3.13` to `>=3.11,<3.13`, because DuckDB
2.0.0 requires Python 3.11+. The sensor/.NET DuckDB integration was not changed.

The following RC-01/02 notes are historical evidence, superseded for current
consumer/removal status by the MILESTONE 2 summary above. In particular, the old
1.5.6 coordinator guard/full-suite failure and old DBT `union_by_name=true`
observations are retired, not remaining RC-04 blockers.

The locked PyUtil environment resolves DuckDB 2.0.0 with `dbt-duckdb` 1.9.6 and
dbt-core 1.12.3. Installed adapter metadata declares `duckdb>=1.0.0`; this is
compatibility metadata, not sufficient evidence alone. Actual DBT adapter
registration and parse succeeded, and `dbt show --inline` executed against the
installed 2.0.0 engine, returning `version() = v2.0.0` and the maximum uint32 value.
The parse found 54 models, 97 data tests, 2 operations and 523 macros. DBT compacted
input model SQL at that earlier point explicitly used `union_by_name=true`; MILESTONE
2 now verifies compacted selected scans with name union disabled.

Historical 1.5.6 probe and local test results remain in the evidence below as
historical observations only. They are not required acceptance and must not be
read as a supported-version compatibility claim.

### Commands and results

- `uv lock --upgrade-package duckdb`: resolved PyUtil's 179 packages; DuckDB
  changed from 1.5.6 to 2.0.0. Python 3.10 lock resolution correctly failed before
  the minimum Python version was raised; the resulting environment is Python 3.12.
- `uv run --locked python -c 'import duckdb, dbt.adapters.duckdb ...'`: imported
  both engine and adapter; resolved versions DuckDB 2.0.0, dbt-duckdb 1.9.6,
  dbt-core 1.12.3; DuckDB in-memory connection smoke passed.
- `WINTAP_DBT_DATABASE=<local-temp> WINTAP_DBT_DATASET=<local-temp>
  WINTAP_DBT_START_DAY=20260101 WINTAP_DBT_END_DAY=20260101 uv run --locked dbt
  parse --project-dir wintap_dbt --profiles-dir wintap_dbt`: passed and registered
  `duckdb=1.9.6` adapter.
- Same local environment with `uv run --locked dbt show --inline 'select version()
  as duckdb_version, 4294967295::UINTEGER as uint_max' ...`: returned `v2.0.0`
  and `4294967295`.
- `uv run --locked pytest tests/test_dbt_source_validation.py
  tests/test_compacted_inputs.py -q`: **50 passed, 1 skipped** at that earlier
  milestone; current compacted-input suite result is 7 passed (above).
- Latest targeted repair run: `uv run --locked pytest tests/test_contracts_v1.py
  tests/test_local_compaction_v1.py -q` from `extras/raw-sensor-compact/`:
  **35 passed** on DuckDB 2.0.0. Including existing `tests/test_inventory.py`, the
  focused changed-plus-neighboring run passed **47 tests**. These are distinct from
  legacy-suite totals and add
  nested STRUCT/LIST rejection; planning/pre-write/post-write add/remove/modify
  inventory injections; an independent static 26-family schema oracle; populated
  and explicit-NULL rows with expected multiset comparisons; physical OPTIONAL,
  primitive and timestamp annotation assertions; signature-count grouping; strict
  canonical VARCHAR partitions; and unrestricted >31-day explicit range checking.
- `uv run --locked ruff check ...`: clean after formatting.
- Final updated `uv run --locked pytest -q` from `extras/raw-sensor-compact/`:
  **735 passed, 2 skipped** in 199.05s on DuckDB 2.0.0. This count includes legacy
  standalone subsystem tests; do not present it as the new RC-01/02 test count.

Earlier standalone compactor results (715/2, 721/2, 735/2) and the pre-M2 main
suite failure are historical only. Current post-removal totals are recorded at the
top of this page; no 1.5.6 coordination guard remains in active source. No canonical
S3 source dataset or sensor payload was used; the separately authorized S3 test
used synthetic objects only.

For production-vs-test validation boundaries, the local writer now checks decoded
source/output row counts and per-column non-NULL counts, exact ordered schema,
footer contract metadata, output inventory, and complete source-hour identity
rechecks. Bounded fixture tests retain
bidirectional `EXCEPT ALL` against an independent expected projection; it is not
executed unconditionally over production data. The signature grouping test uses
101 synthetic tiny files across two physical-schema signatures and asserts two
explicit-list query branches. S3 listing/byte limits, DuckDB memory/thread/spill
caps, elapsed task limits, retries/timeouts and concurrent-worker bounds remain
RC-03/05 deployment qualification, not proven by local tests.

### Read-only downstream version inventory and follow-ups

No Analytics application or dependency file was edited. The repository scan found:

| Analytics consumer/project | Recorded DuckDB declaration/lock | Follow-up |
| --- | --- | --- |
| `streamlit/projects/HostActivity` | `duckdb==1.5.6`, lock 1.5.6 | Authorized dependency/lock update to 2.x; exercise app import/query and dashboard paths |
| `streamlit/projects/SmokeTests` | requirements pin `duckdb==1.5.6` | Authorized requirements update and smoke tests on 2.x |
| `2025-exploration` | `duckdb>=1.3.2`, lock 1.5.4 | Decide and test a supported 2.x pin/range |
| `annotations` | `duckdb>=0.10`, lock 1.5.4 | Decide and test a supported 2.x pin/range |
| `validation/process-creation` | optional `duckdb>=1.0.0`, lock 1.5.5 | Test parquet extra on 2.x and constrain if required |
| `validation/perf-collection` | `duckdb>=1.0.0`, lock 1.5.5 | Test collector on 2.x and constrain if required |
| Analytics root `requirements.txt` | `duckdb==0.10.1`, `duckdb-engine==0.11.3`, `magic-duckdb==0.1.27` | Identify active consumers, then separately authorize/update/test; do not blanket-edit historical environment |
| Analytics root `Pipfile` | DuckDB and duckdb-engine unbounded | Establish use/lock and separately qualify |

PyUtil also has legacy root `requirements.txt` (DuckDB 1.1.1) and `Pipfile.lock`
(DuckDB 0.10.1 / duckdb-engine 0.11.2), while `Pipfile` declares DuckDB
unbounded. These are not the active `pyproject.toml` + `uv.lock` resolution that
was changed to 2.0.0. Identify which deployment/workflows still consume those
legacy manifests, then separately update/test them; do not treat them as aligned.

The two v1.5.6 HostActivity/SmokeTests pins are known explicit conflicts with the
new directive. The broader root requirements/Pipfile may include historical or
unrelated apps; ownership and active use need confirmation before migration. These
are cross-repository follow-ups, not claims that every Analytics application has
already moved to 2.x.

## Results

Feature artifacts establish a greenfield file-only goal, hourly larger-shard
output, raw_sensor-only input, explicit disjoint worker ranges, one writer per
hour, manual cleanup after partial failure, and removal of entity/cache context
functionality. Raw files are retained for initial delivery. The local 128 MiB target
is retained as an operational default; the benchmark does not establish a general
performance advantage or a worker-pool need.

## Known Gaps

- Initial current-source review and the scoped implementation closeout are recorded
  in [[wiki/work/raw-sensor-compaction-revisited/source-review]] and this page.
  RC-07 corrections and focused verification are complete and ready for parent final
  acceptance.
- The local synthetic RC-05 size/reader benchmark and bounded but incomplete S3 worker
  scaling are recorded in the MILESTONE 4 closeout above; neither supports a broad
  performance claim. The synthetic serial/parallel S3 round-trip remains historical,
  not production-writer qualification or historical-input testing.
- Broader layout/reader/performance generalization beyond the explicitly bounded
  evidence is not established.
- DuckDB 2.x rollout is not complete across Analytics applications; versions and
  required owner follow-ups are listed in the implementation milestone below.

## Follow-Ups

- RC-03 is accepted for the bounded tested scope only; see parent acceptance and
  exact limitations above. Broader family/history and failure/resource certification
  are not claimed.
- RC-05 local benchmark is complete and S3 worker scaling is inconclusive/incomplete;
  see results above. RC-07 implementation closeout is complete and ready for parent
  final acceptance.
- RC-04 local reader/removal scope is parent-accepted on DuckDB 2.0.0. This is not
  exhaustive DBT model qualification or historical producer/deployment certification.
- Align Analytics Python applications with the directed DuckDB 2.x baseline only
  under their own authorization; do not change .NET sensor package versions as part
  of this Python runtime direction.

## Round-one design evidence — 2026-12-05

### Method and access boundary

Used the existing private PyUtil runtime configuration (the prompt identified a
similar filename variant) with its named AWS profile and dataset root.
Parsed assignment values via python-dotenv without shell-sourcing the file.
An initial parse warning identified a non-assignment line; required configuration
resolved successfully. Neither configuration contents nor full paths containing
identifiers, object keys, host/account names or IP values are retained here.

Inline read-only Python commands used the already-installed PyUtil environment:
`../Wintap-PyUtil/.venv/bin/python - <<'PY' ... PY`. No script, dependency or
environment file was written. Tools: boto3 `list_objects_v2` with exact prefixes,
then `get_object` byte ranges for the final eight bytes and footer; PyArrow
`read_metadata` on an in-memory `PAR1` + footer buffer. No row payloads fetched.
Client connect/read timeouts were 10/20 seconds, with at most two SDK attempts.

Procedure sufficient to repeat with privately supplied dataset settings:

1. List immediate `raw_sensor` family prefixes (limit 100) and process/network day
   prefixes (limit 1,000); three discovery LIST calls, no truncation.
2. List five exact family/hour prefixes at **2026-12-04 12:00 UTC**, up to three
   1,000-key pages each; all five completed in one page. Group by protocol and
   recognized filename event token without printing filenames/host prefixes.
3. Select first/middle/last object per observed variant (three per variant;
   maximum 18 per family). Read footer only, cap footer size at 2 MiB, collect
   field/type/nullability, rows and row-group counts.
4. Cross-check one file per process/stop/TCP/UDP variant in **2026-11-26 12:00 UTC**
   and **2026-12-04 00:00 UTC**, one bounded LIST per family/hour. No listing
   truncation in these four calls either.

### Aggregate results

The initial listing exposed **17 families**. Main-hour inventory:

| Family | Objects | Bytes | Footer samples | Sample variant column counts |
| --- | ---: | ---: | ---: | --- |
| `raw_process` | 771 | 7,275,470 | 6 | process 27; stop 26 |
| `raw_process_conn_incr` | 916 | 9,346,494 | 6 | TCP 31; UDP 29 |
| `raw_host` | 37 | 229,415 | 3 | 20 |
| `pidstat` | 158 | 6,905,650 | 3 | 26 |
| `raw_process_file` | 463 | 13,487,106 | 3 | 14 |

Process object counts: 376 process and 395 process-stop. Network: 463 TCP and
453 UDP. These are filename/partition categories, not row-level ActivityType or
OS verification. Payload rows and identifiers were not inspected.

The 21 main-hour sampled footers showed one row group per sampled file. Main
inspection used **47 S3 calls**, transferring **68,092 footer bytes**. Cross-hour
inspection used **20 S3 calls** and **29,204 footer bytes**, sampling eight more
files. Including discovery: **70 explicit SDK calls**, **29 sampled files** and
**97,296 footer bytes** (excluding LIST response bytes and SDK retries).

All eight cross-hour variants matched their first cross-hour sample's field/type
signature; inspection also agrees with the main-hour field lists. No sampled
shared-field type conflicts. Candidate payload union sizes: process **39**,
network **31**. TCP's two extra fields are `SourceIpAddressString` and
`DestinationIpAddressString`; sampled UDP lacks them. Samples contain no physical
`dayPK`, `hourPK` or `protoPK`. Candidate physical partition additions and field
types are documented in [[wiki/work/raw-sensor-compaction-revisited/schema-contract]].

### Source review commands and results

- Read current CLI, compaction, engine, inventory, config, storage and manifests;
  inspected producer mapping/models and DBT path/scan/bronze consumers.
- Read-only `Path.glob('*.py')` / `splitlines()` measurement: **19 modules,
  8,431 physical source lines**, excluding tests and the coordination package.
- Documentation check: nine feature pages parse as YAML with all required
  frontmatter; 39 grounding paths exist and 42 wikilinks resolve. Candidate field
  tables contain 39 distinct process and 31 distinct network payload fields.
  Feature whitespace/identifier-pattern checks and `git diff --check` pass;
  new content was reviewed for private identifiers. These are documentation
  checks, not execution/schema-fidelity tests.
- Existing engine: leaf-local schema union, ZSTD, 2,048-row groups for multifile
  writes, single-source sharding bypass. Existing DBT scans raw+compacted with
  name union enabled. Findings and proposed dispositions are in the source review.

### Limits and disposition

- No runtime implementation, local Parquet writing, live compaction, S3 PUT,
  deletion, DBT build or benchmark was performed.
- No all-file schema census, row-value fidelity proof, OS-diverse qualification,
  current-version deployment proof or measured performance gain is claimed.
- Twelve listed families remain unsampled; process/network snapshots across three
  hours do not prove absence of historical/schema drift elsewhere.
- Read-only inspection substantiates the design need. Before contract freeze,
  define all enabled families from producer sources, cross-check recorded variants,
  and qualify projections on isolated fixtures/data.

## Producer-first review and retention decision — 2026-12-05

- Recorded explicit human approval of raw-source retention for first implementation
  and qualification; RC-06 deletion is deferred beyond first delivery.
- Read producer model, serializer, Parquet writer and raw routing paths. Added a
  source-coverage map and source-derived file/pidstat candidate field tables to
  [[wiki/work/raw-sensor-compaction-revisited/schema-contract]]. Process/network
  candidates remain consistent with the inspected producer projections.
- Identified runtime first-row type inference, default serializer field overrides,
  registry's emitted HostHame spelling and separate DateTime boundary, plus the
  distinct pidstat and diagnostic smoke writers. Physical timestamp and historical
  NULL-type compatibility still require targeted checks before contract freeze.
- This pass used local source reads only; no additional S3 inspection, writer
  execution, compaction or performance measurement.
- Documentation checks: inline Python/YAML/path checks pass for nine frontmatters,
  55 grounding paths and 43 wikilinks; four candidate tables contain the expected
  39/31/14/26 distinct payload fields. Whitespace/private-identifier pattern checks
  and `git diff --check` pass. These checks do not certify physical output schemas.

## Family-catalog closure — 2026-12-05

### Bounded recorded-schema cross-check

Used the same private settings and read-only boto3/PyArrow method as round one.
The configured raw-sensor dataset is a parent root; appended `raw_sensor/`, as the
DBT path macro does. An initial local assertion used the local output-root setting
and stopped before network access. One preliminary parent-prefix LIST established
the dataset level; neither private setting values nor full object keys were logged.

The main inspection made **86 SDK calls**: one family-prefix LIST, two delimiter
LISTs per family to select its latest listed day/hour, one bounded (1,000-key)
object LIST per family/hour, and two ranged GETs per selected Parquet object.
No listing was truncated. Read the first listed Parquet object's footer per family:
**17 footer samples, 44,499 bytes including eight-byte trailers**, no row payloads.
Total for this pass including preliminary LIST: **87 calls** (excludes SDK retries).
Footer cap 2 MiB; connect/read timeout 10/20 seconds; at most two SDK attempts.

| Family | Sample payload fields | Selected UTC upload hour |
| --- | ---: | --- |
| pidstat | 26 | 2026-12-05 16 |
| raw_apicall | 21 | 2026-12-05 16 |
| raw_cputrigger | 23 | 2026-12-05 16 |
| raw_eventlogevent | 14 | 2026-12-05 16 |
| raw_focuschange | 10 | 2026-12-05 11 |
| raw_host | 20 | 2026-12-05 16 |
| raw_imageload | 17 | 2026-12-05 16 |
| raw_macip | 15 | 2026-12-05 16 |
| raw_powershell | 19 | 2026-12-04 22 |
| raw_process | 27 (start variant) | 2026-12-05 16 |
| raw_process_conn_incr | 31 (TCP variant) | 2026-12-05 16 |
| raw_process_file | 14 | 2026-12-05 16 |
| raw_process_registry | 18 | 2026-12-05 16 |
| raw_sessionchange | 12 | 2026-12-05 04 |
| raw_smoke_test | 17 | 2026-11-27 17 |
| raw_windowsshell | 12 | 2026-12-04 22 |
| raw_wmi | 18 | 2026-12-05 16 |

Latest listed partitions were used for schema checks, not closed-hour compaction
qualification. Existing round-one evidence covers the process-stop/UDP counterparts.
All 17 sampled family schemas match the relevant current producer definitions.
No inferred deployment-version match or exhaustive historical census is claimed.

Physical exceptions resolved in the design: API access/status fields are uint32;
registry EventTime, CPU Timestamp and pidstat time are INT64 microseconds with
isAdjustedToUTC=false; smoke's three timestamps use true. Reject wrong-typed NULL
columns and alternate timestamp units/flags rather than invent coercion rules.
See [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]].

### In-memory type probes (not Parquet qualification)

Ran inline Python with both existing PyUtil interpreters: main `.venv/bin/python`
(DuckDB 1.5.6 at that historical time) and
`extras/raw-sensor-compact/.venv/bin/python` (DuckDB 2.0.0).
An in-memory SQL CTE selected maximum UINTEGER, typed NULL UINTEGER, a synthetic
TIMESTAMP and TIMESTAMPTZ with nonzero microseconds. With `SET TimeZone='UTC'`,
`typeof` and `epoch_us` assertions passed on both versions (expected epoch
microseconds 946684800123456). No file writing or dependency installation occurred.

Initial Python datetime assertions exposed two probe issues: session timezone was
not pinned, then the isolated 2.0.0 Python datetime fetch required absent `pytz`.
The final SQL-side boolean/type/value comparisons avoid fetching Python datetime
objects. This does not prove the missing Python dependency is fixed; implementation
should keep file compaction in SQL or separately qualify any datetime-fetch path.
These are type-expression checks only, not COPY/readback or cross-hour tests.

### Closure disposition

The design baseline enumerates 26 routes (17 sampled, nine source-only), fixed
field expansion/order, unsigned/timestamp/null-type policies, and digest packaging
rules. Full Parquet projection/fidelity qualification remains RC-01/02. Expanded
the concrete downstream removal checklist, including DBT hooks and configuration
imports. Implementation authorization/branch, final reader/layout review and
benchmark gates remain explicit handoff conditions.

Documentation validation: inline Python parsed ten frontmatters, verified 74
grounding paths and 53 wikilinks, checked 26 unique routes, and independently
compared all 14 default-route field/type maps with live C# properties plus the
serializer's common overrides. Specialized table field totals match their declared
counts. Whitespace/private-identifier pattern checks passed. The first checker
iteration caught a JSON example resembling a wikilink; its notation was corrected.
A second checker iteration misclassified a reference-table row containing a slash;
the checker was narrowed to explicit common-group rows and passed. These were
documentation/checker issues, not runtime schema failures.
