# Slice 01 — Republic of Asteria
First interactive offline political sandbox. Source snapshot 5b1d659fb6574c5acd22875bb4565233ccb95115, in PR #4. The seventh crate, persistence, uses immutable local checkpoint generations. The simulation CLI now has a separate statecraft binary; the previous qualification binary remains the default.

## Run
From repository root, with Cargo installed:
```sh
cargo run --locked --offline -p simulation-cli --bin statecraft -- ./asteria-save
```
For a saved session, append --resume. Commands in the tutorial:
```text
roles
status
propose 3 1 3000
vote 3 1 yes
vote 4 1 yes
enact 1 1
spend 2 1 1000
schedule 2 1 500 2
save
advance 2
timeline
save
quit
```
Five initial officials: 1 executive, 2 treasurer, 3/4/5 legislators. The player explicitly selects the acting official per command (tutorial sandbox, not yet career/AI). Initial treasury 10,000 synthetic units. Majority required before enactment; spending checked against appropriations and treasury. Scheduled transfers are authorized when executed, not when scheduled. Manual advance does not trigger the benchmark's synthetic proposal generator. Session limited to 120 ticks and 10,000 allocated commands. No real-world political targeting.

## Save/recovery
SCP00001 wraps existing SCG00001 bytes with generation, length and FNV-1a checksum (accidental corruption only). Writes use create-new temporary file, file sync, rename to new generation, directory sync on Unix. Retain all previous generations; ignore temporary files and fall back to newest valid committed generation. Single writer only; not a claim of multiwriter or physical power-loss safety, authenticated saves, bounded disk usage or SQLite. Windows directory sync not implemented. Scenario currently hardcoded; separate data-driven manifest and player career remain open.

## Qualification
python research/vertical-slice/verify.py runs actual separate native CLI processes and checks the budget cycle, refusals, scheduled actions, save/reopen, corrupt latest fallback, incomplete temporary file, byte-identical replay, invalid input, accidental new game prevention and all-invalid failure. Existing RD-01I non-regression harness runs separately. Personal runner snapshot e5f2d901b20e57884bc5592125765fbce6f4ccc7; 21 staged Git blobs match the source. Run https://github.com/EagleFox31/project-registry/actions/runs/47711669811 . Artifacts are temporary (7 days). Actual outcomes to be recorded from job evidence.

## Next
Data-driven scenario, player role boundary, first basic decision loop UI in Godot 2D and native SQLite qualification. No graphical client, population model, national economy or completed 15–30 minute gameplay experience yet. PR #4 remains open; organization CI still blocked.

## Actual Linux qualification
Run 47711669811 Linux job 146278549219 succeeded. Existing 30/30 canonical state baseline and event regressions preserved. Actual native console playthrough: all 10 checks passed, 11 decisions including 4 refusals, final day 2, treasury 8,500 and service expenditure 1,500, no pending event. Checkpoint payload SHA-256 a9cfa31d14741425e0e0b1921c801cc89e09d97d50b53636a1879894a6ceced0. Transcripts and regression reports retained in evidence/. Linux artifact 16013971424 (seven-day retention). Windows job 146278548503 subsequently passed all 10 checks. Its checkpoint payload SHA-256 matches Linux exactly, and all 30 regression state and event stream fingerprints match. Windows artifact 16013691609 (seven-day retention). Both playthroughs and regression reports are retained in evidence/. Combined 20/20 playthrough checks; no physical power-loss qualification.
