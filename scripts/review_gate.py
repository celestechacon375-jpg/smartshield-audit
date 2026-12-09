#!/usr/bin/env python3
"""Validate review metadata and base policy; never execute target code."""
import argparse
import json
import re
import sys
from pathlib import Path
from gate import AREAS, evaluate, present


def revision_ok(value):
    return isinstance(value, str) and re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})', value) is not None


def evaluate_review(report, revision):
    code, base = evaluate(report)
    gaps = []
    review = report.get('review')
    if not isinstance(review, dict):
        review = {}
    if not revision_ok(revision) or review.get('revision') != revision:
        gaps.append('revision mismatch or invalid revision')
    budget = review.get('max_rounds', 5)
    if type(budget) is not int or not 2 <= budget <= 20:
        gaps.append('invalid review budget')
        budget = 5
    rounds = review.get('rounds')
    if not isinstance(rounds, list) or not 2 <= len(rounds) <= budget:
        gaps.append('invalid round count')
        rounds = []
    for i, row in enumerate(rounds, 1):
        if (not isinstance(row, dict) or type(row.get('number')) is not int
                or row.get('number') != i or not revision_ok(row.get('revision'))
                or not all(present(row.get(k)) for k in ('reviewer', 'method', 'evidence'))
                or type(row.get('new_findings')) is not int or row['new_findings'] < 0
                or type(row.get('tests_pass')) is not bool):
            gaps.append(f'round #{i}: invalid record')
    if len(rounds) >= 2 and all(isinstance(row, dict) for row in rounds[-2:]):
        a, b = rounds[-2:]
        if any(row.get('revision') != revision or row.get('new_findings') != 0
               or row.get('tests_pass') is not True for row in (a, b)):
            gaps.append('final two rounds must verify current revision without new findings')
        if a.get('method') == b.get('method') or a.get('reviewer') == b.get('reviewer'):
            gaps.append('final rounds require distinct methods and reviewer IDs')
    else:
        gaps.append('missing convergence evidence')
    for area in AREAS:
        entry = report['coverage'].get(area)
        if not isinstance(entry, dict) or entry.get('revision') != revision:
            gaps.append('stale coverage: '+area)
    for i, f in enumerate(report['findings'], 1):
        if not isinstance(f, dict):
            continue
        if f.get('status') in ('verified_fixed', 'false_positive'):
            if (not present(f.get('reviewer')) or not present(f.get('verifier'))
                    or f.get('reviewer') == f.get('verifier')
                    or f.get('verification_revision') != revision):
                gaps.append(f'finding #{i}: independent current verification missing')
    final = 1 if code == 1 else 2 if code == 2 or gaps else 0
    return final, {'status': {0:'POLICY_PASS',1:'BLOCK',2:'INCOMPLETE'}[final],
                   'base_policy': base, 'review_gaps': gaps, 'round_count': len(rounds)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('report', type=Path)
    p.add_argument('--revision', required=True, help='trusted target commit/snapshot identifier')
    args = p.parse_args()
    try:
        if args.report.stat().st_size > 2_000_000:
            raise ValueError('oversized report')
        code, result = evaluate_review(json.loads(args.report.read_text(encoding='utf-8')), args.revision)
    except (OSError, ValueError, TypeError, UnicodeError, RecursionError):
        code, result = 2, {'status':'INCOMPLETE','error':'invalid or unreadable report'}
    print(json.dumps(result, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main())
