#!/usr/bin/env python3
"""Confere material declarado no checkpoint vigente; somente leitura, sem PJe."""
import argparse
import hashlib
import json
import re
from pathlib import Path

CNJ = re.compile(r"^\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}$")
BODY_SUFFIXES = {'.txt', '.html', '.htm', '.md', '.docx', '.pdf'}


def artifacts(items):
    results = []
    for item in items or []:
        path = Path(item.get('path', ''))
        expected = item.get('sha256')
        error = None
        digest = None
        try:
            if not path.is_absolute() or not path.is_file():
                raise ValueError('arquivo local absoluto ausente')
            raw = path.read_bytes()
            if not raw:
                raise ValueError('arquivo vazio')
            digest = hashlib.sha256(raw).hexdigest()
            if not isinstance(expected, str) or digest != expected:
                raise ValueError('hash ausente ou divergente')
        except (OSError, ValueError) as exc:
            error = str(exc)
        results.append({'path': str(path), 'sha256': digest, 'valid': error is None,
                        'body_candidate': path.suffix.lower() in BODY_SUFFIXES,
                        'error': error})
    return results


def evaluate(checkpoint, cnj):
    scope = checkpoint.get('current_process_scope', {})
    cnjs = scope.get('cnjs', [])
    gate = checkpoint.get('case_material_gate_current', {})
    rows = gate.get('rows', [])
    errors = []
    if not CNJ.fullmatch(cnj) or cnj not in cnjs:
        errors.append('CNJ inválido ou fora do escopo vigente')
    if len(cnjs) != len(set(cnjs)) or scope.get('count') != len(cnjs):
        errors.append('escopo duplicado ou contagem divergente')
    if any(not isinstance(x, str) or not CNJ.fullmatch(x) for x in cnjs):
        errors.append('identidade inválida no escopo')
    matches = [r for r in rows if r.get('cnj') == cnj]
    if len(matches) != 1:
        errors.append('registro atual ausente ou duplicado')
    if gate.get('scope_count') != len(cnjs):
        errors.append('gate diverge da contagem vigente')
    if errors:
        return {'cnj': cnj, 'action': 'reconcile', 'errors': errors,
                'can_create': False, 'owner': 'SENTENÇAS PJE / operador único'}
    row = matches[0]
    thread = row.get('thread_id')
    if thread and sum(r.get('thread_id') == thread for r in rows) > 1:
        errors.append('mesma canônica vinculada a mais de um CNJ')
    proposal_files = artifacts(row.get('proposal_artifacts', row.get('verified_local_artifacts', [])))
    autos_files = artifacts(row.get('autos_artifacts', []))
    proposal_declared = row.get('proposal_available') is True or row.get('capture_available') is True
    proposal_available = (proposal_declared and any(r['valid'] and r['body_candidate'] for r in proposal_files)
                          and all(r['valid'] for r in proposal_files))
    autos_useful = (row.get('autos_useful') is True and bool(autos_files)
                   and all(r['valid'] for r in autos_files))
    for kind, files in [('proposta', proposal_files), ('autos', autos_files)]:
        errors.extend(kind + ': ' + r['path'] + ': ' + r['error'] for r in files if r['error'])
    # Declarações de integralidade/identidade não são inferidas de bytes ou nomes.
    # Os campos atuais capture/proposal_available têm esse alcance conforme o contrato.
    if row.get('proposal_complete') is False or row.get('identity_verified') is False:
        proposal_available = False
        errors.append('proposta parcial ou identidade declarada divergente')
    package = {'cnj': cnj, 'files': sorted([(r['path'], r['sha256']) for r in proposal_files + autos_files]),
               'decision_ref': row.get('decision_ref'), 'directive_ref': row.get('directive_ref'),
               'human_decisions': row.get('human_decisions', []), 'command': row.get('command')}
    fingerprint = hashlib.sha256(json.dumps(package, sort_keys=True).encode()).hexdigest()
    receipt_declared = row.get('delivery_reconciled') is True
    receipt_matches = (receipt_declared and thread is not None and proposal_available
                       and row.get('delivery_fingerprint') == fingerprint)
    blocked = row.get('organizational_block') is True
    if blocked:
        action = 'organizational-block'
    elif errors:
        action = 'reconcile'
    elif thread:
        if not proposal_available:
            action = 'collect-for-canonical'
        elif receipt_matches:
            action = 'reuse-received'
        elif receipt_declared and not row.get('delivery_fingerprint'):
            action = 'verify-receipt-version'
        else:
            action = 'deliver-to-canonical'
    elif row.get('client_thread_id'):
        action = 'wait-thread-identity'
    elif proposal_available and autos_useful:
        action = 'eligible-create'
    else:
        action = 'collect-before-create'
    missing = []
    if not proposal_available:
        missing.append('proposta humana integral disponível em arquivo válido')
    if not autos_useful:
        missing.append('autos úteis declarados com arquivos/hashes; disponibilidade desconhecida, não ausência dos autos')
    return {'cnj': cnj, 'thread_id': thread, 'action': action,
            'can_create': action == 'eligible-create', 'proposal_available': proposal_available,
            'proposal_source': row.get('capture_source', 'captura declarada' if row.get('capture_available') else None),
            'independent_pje_capture_verified': row.get('independent_pje_capture_verified', None),
            'autos_useful': autos_useful, 'coverage_confirmed': row.get('coverage_confirmed', None),
            'receipt_declared': row.get('delivery_reconciled', False), 'receipt_version_matches': receipt_matches,
            'fingerprint': fingerprint, 'decision_ref': row.get('decision_ref'),
            'human_decisions': row.get('human_decisions', []), 'missing': missing, 'errors': errors,
            'proposal_artifacts': proposal_files, 'autos_artifacts': autos_files,
            'owner': 'SENTENÇAS PJE / operador único',
            'limits': 'Valida arquivos e declarações; não comprova leitura, mérito, PJe ou aprovação. Preserva decisões humanas.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--cnj', required=True)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.checkpoint.read_text()), args.cnj)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        result = {'action': 'reconcile', 'can_create': False, 'errors': [str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get('errors') else 0


if __name__ == '__main__':
    raise SystemExit(main())
