"""Candidate record validator; never legal verification or action authorization."""
import json
import sys
from datetime import date

GATES = {f'G{i}' for i in range(1, 7)}
STATUSES = {'PASS', 'HOLD', 'FAIL', 'N/A'}

def day(value):
    if not isinstance(value, str):
        raise ValueError('date must be ISO string')
    return date.fromisoformat(value)

def evaluate(case):
    if not isinstance(case, dict):
        raise ValueError('case must be an object')
    if case.get('profile') != 'florida-land-v0.1':
        raise ValueError('unsupported profile')
    for key in ('case_id', 'jurisdiction', 'parcel_id', 'objective'):
        if not isinstance(case.get(key), str) or not case[key].strip():
            raise ValueError(f'missing {key}')
    as_of = day(case.get('as_of'))
    gates = case.get('gates')
    if not isinstance(gates, list) or any(not isinstance(g, dict) for g in gates):
        raise ValueError('gates must be objects')
    ids = [g.get('id') for g in gates]
    if len(ids) != 6 or set(ids) != GATES:
        raise ValueError('exactly one each of G1-G6 required')
    evidence = case.get('evidence')
    if not isinstance(evidence, list):
        raise ValueError('evidence must be a list')
    index = {}
    for item in evidence:
        if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id'].strip():
            raise ValueError('invalid evidence identity')
        if item['id'] in index:
            raise ValueError('duplicate evidence identity')
        index[item['id']] = item
    rows = []
    for gate in sorted(gates, key=lambda g: g['id']):
        status = gate.get('status')
        if status not in STATUSES:
            raise ValueError('invalid gate status')
        if not isinstance(gate.get('rationale'), str) or not gate['rationale'].strip():
            raise ValueError('gate rationale required')
        refs = gate.get('evidence_ids')
        if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs) or len(set(refs)) != len(refs):
            raise ValueError('evidence_ids must be unique strings')
        issues = []
        if status in {'PASS', 'N/A', 'FAIL'}:
            if not isinstance(gate.get('reviewer'), str) or not gate['reviewer'].strip():
                issues.append('reviewer missing')
            try:
                if day(gate.get('reviewed_on')) > as_of:
                    issues.append('future review')
            except (ValueError, TypeError):
                issues.append('review date missing or invalid')
            if not refs:
                issues.append('evidence missing')
            if status == 'N/A' and not gate.get('scope_determination'):
                issues.append('N/A scope determination missing')
            for ref in refs:
                ev = index.get(ref)
                if ev is None:
                    issues.append(f'{ref}: missing reference')
                    continue
                if ev.get('state') != 'VERIFIED':
                    issues.append(f'{ref}: unverified/disputed evidence')
                if not isinstance(ev.get('source'), str) or not ev['source'].strip():
                    issues.append(f'{ref}: source missing')
                applies = ev.get('applies_to')
                if not isinstance(applies, list) or gate['id'] not in applies:
                    issues.append(f'{ref}: gate applicability missing')
                try:
                    observed, valid = day(ev.get('reviewed_on')), day(ev.get('valid_until'))
                    if not observed <= as_of <= valid:
                        issues.append(f'{ref}: outside validity window')
                except (ValueError, TypeError):
                    issues.append(f'{ref}: invalid validity window')
        effective = 'HOLD' if issues else status
        # An asserted FAIL remains a stop even when its support is incomplete.
        if status == 'FAIL':
            effective = 'FAIL'
        rows.append({'id':gate['id'], 'asserted_status':status, 'effective_status':effective, 'issues':issues})
    states = {row['effective_status'] for row in rows}
    outcome = 'STOP' if 'FAIL' in states else 'HOLD' if 'HOLD' in states else 'REVIEW_COMPLETE_NOT_AUTHORIZATION'
    return {'profile':case['profile'], 'case_id':case['case_id'], 'as_of':case['as_of'],
            'outcome':outcome, 'action_authorized':False, 'legal_applicability_verified_by_software':False,
            'gates':rows, 'boundary':'Record checks only. No legal, ecological, capital or deployment approval.'}

if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: evaluate.py CASE.json')
        with open(sys.argv[1], encoding='utf-8') as stream:
            result = evaluate(json.load(stream))
        print(json.dumps(result, indent=2))
        sys.exit(0 if result['outcome'] == 'REVIEW_COMPLETE_NOT_AUTHORIZATION' else 2)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({'outcome':'HOLD', 'action_authorized':False, 'error':str(exc)}))
        sys.exit(2)
