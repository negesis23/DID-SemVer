from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml
from markdown_it import MarkdownIt
from pydantic import ValidationError

from didsemver.domain.models import Category, RuleNode, RuleSpec, Severity, Violation
from didsemver.domain.parser.parse_frontmatter import parse_frontmatter
from didsemver.domain.parser.parse_legacy_bullets import _parse_legacy_bullets
from didsemver.domain.parser.parser_constants import CHECKBOX_RE, RULE_HEADING_RE


def parse_governance_markdown(
    file_path: Path,
    category: Category,
    feature: str = "",
) -> tuple[dict[str, RuleNode], list[Violation]]:
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    violations: list[Violation] = []
    try:
        fm, body = parse_frontmatter(raw)
    except yaml.YAMLError as exc:
        violations.append(Violation(
            code="SPEC_YAML_ERROR",
            severity=Severity.BLOCKER,
            source_file=str(file_path),
            line_no=1,
            message=f"Invalid frontmatter YAML: {exc}",
        ))
        fm, body = {}, raw

    md = MarkdownIt("commonmark")
    tokens = md.parse(body)
    lines = body.splitlines()

    rules: dict[str, RuleNode] = {}
    headings: list[tuple[int, str, str]] = []

    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag == "h2" and tok.map:
            title_txt = tokens[i + 1].content.strip()
            if m := RULE_HEADING_RE.match(title_txt):
                headings.append((tok.map[0], m.group(1).strip(), m.group(2).strip()))

    for idx, (start_line, rid, title) in enumerate(headings):
        end_line = headings[idx + 1][0] if idx + 1 < len(headings) else len(lines)
        block_text = "\n".join(lines[start_line + 1 : end_line])

        spec_dict: dict[str, Any] = {}
        found_fence = False
        for tok in tokens:
            if (
                tok.type == "fence"
                and tok.map
                and start_line < tok.map[0] < end_line
                and "didsemver" in (tok.info or "")
            ):
                found_fence = True
                try:
                    loaded = yaml.safe_load(tok.content)
                    if isinstance(loaded, dict):
                        spec_dict = loaded
                    elif loaded is not None:
                        violations.append(Violation(
                            code="SPEC_SCHEMA_INVALID",
                            severity=Severity.BLOCKER,
                            rule_id=rid,
                            source_file=str(file_path),
                            line_no=start_line + 1,
                            message=f"YAML block in {rid} must be a mapping, got {type(loaded).__name__}",
                        ))
                except yaml.YAMLError as exc:
                    violations.append(Violation(
                        code="SPEC_YAML_ERROR",
                        severity=Severity.BLOCKER,
                        rule_id=rid,
                        source_file=str(file_path),
                        line_no=start_line + 1,
                        message=f"Invalid YAML in {rid}: {exc}",
                    ))
                break

        if not found_fence and not spec_dict:
            spec_dict = _parse_legacy_bullets(lines[start_line + 1 : end_line])

        try:
            validated_spec = RuleSpec.model_validate(spec_dict)
        except ValidationError as exc:
            violations.append(Violation(
                code="SPEC_SCHEMA_INVALID",
                severity=Severity.BLOCKER,
                rule_id=rid,
                source_file=str(file_path),
                line_no=start_line + 1,
                message=f"Schema validation error in {rid}: {exc.errors()[0].get('msg', str(exc))}",
            ))
            validated_spec = RuleSpec()

        checks = CHECKBOX_RE.findall(block_text)
        node = RuleNode(
            rule_id=rid,
            category=category,
            module=str(fm.get("module", file_path.stem)),
            feature=feature,
            title=title or rid,
            file_path=str(file_path),
            line_no=start_line + 1,
            enforcement_stage=str(fm.get("enforcement_stage", "0x02-ALP")),
            version_weight=str(fm.get("version_weight", "MINOR")),
            semantic_label=str(fm.get("semantic_label", "feat")),
            spec=validated_spec,
            checkboxes_total=len(checks),
            checkboxes_done=sum(1 for c in checks if c.lower() == "x"),
            content_hash=hashlib.sha256(block_text.encode("utf-8")).hexdigest()[:16],
        )
        if rid in rules:
            violations.append(Violation(
                code="SPEC_DUPLICATE_ID",
                severity=Severity.BLOCKER,
                rule_id=rid,
                source_file=str(file_path),
                line_no=start_line + 1,
                message=f"Duplicate rule ID `{rid}`",
            ))
        else:
            rules[rid] = node

    return rules, violations
