#!/usr/bin/env python3
"""Evaluate a manually reviewed security report; not a vulnerability scanner."""
import argparse
import json
from pathlib import Path
import sys

AREAS = 'auth authorization input secrets dependencies configuration privacy business_logic regression'.split()
SEVERITIES = {'critical', 'high', 'medium', 'low', 'info'}
STATUSES = {'open', 'suspected', 'verified_fixed', 'false_positive', 'accepted_risk'}


def present(v):
    return isinstance(v, str) and bool(v.strip())


def evaluate(report):
    if not isinstance(report, dict):
        raise ValueError('invalid report')
    gaps, blockers = [], []
    if not present(report.get('scope')):
        gaps.append('missing scope')
    coverage = report.get('coverage')
    if not isinstance(coverage, dict):
        raise ValueError('missing coverage object')
    for area in AREAS:
        item = coverage.get(area)
        if not isinstance(item, dict) or item.get('status') not in ('verified', 'not_applicable') or not present(item.get('evidence')):
            gaps.append('coverage: '+area)
    findings = report.get('findings')
    if not isinstance(findings, list):
        raise ValueError('missing findings list')
    seen = set()
    for i, f in enumerate(findings, 1):
        label = f'finding #{i}'  # Never echo arbitrary report text or secrets.
        if not isinstance(f, dict) or not present(f.get('id')) or f['id'] in seen:
            gaps.append(label+': invalid or duplicate ID'); continue
        seen.add(f['id'])
        sev, status = f.get('severity'), f.get('status')
        if not isinstance(sev, str) or sev not in SEVERITIES or not isinstance(status, str) or status not in STATUSES or not present(f.get('evidence')):
            gaps.append(label+': invalid severity/status/evidence'); continue
        if status in {'verified_fixed','false_positive'} and not present(f.get('verification')):
            gaps.append(label+': missing verification')
            if sev in {'high','critical'}: blockers.append(label)
        elif status == 'accepted_risk' and not all(present(f.get(k)) for k in ('approved_by','reason')):
            gaps.append(label+': missing risk approval')
        if sev in {'high','critical'} and status not in {'verified_fixed','false_positive'}:
            blockers.append(label)
        elif status == 'suspected':
            gaps.append(label+': unresolved suspicion')
    code = 1 if blockers else 2 if gaps else 0
    return code, {'status': {0:'POLICY_PASS',1:'BLOCK',2:'INCOMPLETE'}[code], 'blockers': blockers, 'coverage_gaps': gaps, 'finding_count': len(findings)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('report', type=Path)
    args = p.parse_args()
    try:
        if args.report.stat().st_size > 2_000_000: raise ValueError('oversized report')
        code, result = evaluate(json.loads(args.report.read_text(encoding='utf-8')))
    except (OSError, ValueError, UnicodeError, TypeError, RecursionError):
        code, result = 2, {'status':'INCOMPLETE','error':'invalid or unreadable report'}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code

if __name__ == '__main__': sys.exit(main())
