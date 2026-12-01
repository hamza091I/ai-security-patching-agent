"""Attach a recommended patch to every finding.

Order of preference:
1. "exact" - the whole-file patcher rewrote the flagged line, so we show the
   real before/after lines from the user's own code.
2. "pattern" - we show the user's line next to the secure pattern for that CWE.
3. "advice" - nothing concrete, just the recommendation text.
"""
import difflib

from scanner.patching.fix_library import secure_pattern


def _line_map(original_lines, patched_lines):
    """For each changed original line number, the replacement lines."""
    replaced = {}
    matcher = difflib.SequenceMatcher(a=original_lines, b=patched_lines, autojunk=False)
    for tag, a_start, a_end, b_start, b_end in matcher.get_opcodes():
        if tag in ("replace", "delete"):
            old_count, new_block = a_end - a_start, patched_lines[b_start:b_end]
            for offset in range(old_count):
                # Pair lines one-to-one; extra new lines stay with the last old line.
                last = offset == old_count - 1
                replaced[a_start + offset + 1] = new_block[offset:] if last else new_block[offset:offset + 1]
        elif tag == "insert" and a_start > 0:
            # Inserted lines (like a decorator) belong to the line right after them.
            replaced.setdefault(a_start + 1, patched_lines[b_start:b_end] + original_lines[a_start:a_start + 1])
    return replaced


def attach_patches(code, patched_code, findings):
    original_lines = code.splitlines()
    patched_lines = (patched_code or code).splitlines()
    changed = _line_map(original_lines, patched_lines)
    for finding in findings:
        line = int(finding.get("line_start") or finding.get("line") or 0)
        before = original_lines[line - 1] if 0 < line <= len(original_lines) else finding.get("evidence", "")
        indent = before[: len(before) - len(before.lstrip())]
        pattern = secure_pattern(finding.get("cwe_id", ""), finding.get("language", "python"))
        if line in changed and changed[line] != [before]:
            finding["fix"] = {"kind": "exact", "line": line, "before": before,
                              "after": "\n".join(changed[line]) or "# (line removed)",
                              "why": pattern[1] if pattern else finding.get("recommendation", "")}
        elif pattern:
            snippet, why, _bad = pattern
            finding["fix"] = {"kind": "pattern", "line": line, "before": before,
                              "after": "\n".join(indent + part for part in snippet.splitlines()), "why": why}
        else:
            finding["fix"] = {"kind": "advice", "line": line, "before": before, "after": "",
                              "why": finding.get("recommendation") or "Review this line by hand."}
    return findings
