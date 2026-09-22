# Log Title

> Document class: Record.
> Responsibility: Preserve [the events or decisions this log owns] for [scope]; current rules and current status live in the documents identified below.
> Maintenance: Append new entries without changing existing ones. Record corrections as new entries and identify what they correct. Keep this header sufficient to guide routine maintenance without loading the skill.
> Ordering and timezone: Newest entries first; timestamps use [the repository's explicitly chosen timezone]. For equal or uncertain times, preserve recorded order unless a different order is supported and explicitly approved.

Boundary Notes:
- Primary content type handled by this log
- Related content that belongs in sibling logs or files
- Optional routing notes for adjacent documents

Record Format:
- New record blocks use `## YYYY-MM-DD HH:mm | Title` with an actual timestamp precise to the minute.
- Existing ISO timestamps with seconds or timezone offsets retain their precision. Historical date-only entries retain their original dates; do not invent a missing time.
- In-block subheadings use `###`
- Status labels should be explicit and reused consistently

---

## 2026-09-21 18:05 | First Entry Title

- **Context**: What this entry is about.
- **Result**: Status or finding at the time of this entry.

### Notes

- Follow-up details.

### Decisions At This Time

- A next action decided at this point, if relevant. Its current execution status belongs in the appropriate State document.
