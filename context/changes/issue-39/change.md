---
change_id: issue-39
title: Status answer also lists work done in local sessions, version 0.10.6
status: implemented
created: 2026-12-18
updated: 2026-12-18
---

## Notes

Backfilled from PR #43 (branch feat/rs-status-local-work/39) — as-built record; planning step was skipped. No forward plan.

## Summary

The rs-status playbook presents the `local_work` array of `list_my_issues` inside the existing groups, marked as local (open → in progress, merged → done recently, closed left out, never under waiting for you). Read-only: no action, handles never passed to other tools. Version 0.10.4 → 0.10.6.
