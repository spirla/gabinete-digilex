import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import case_material as cm

CNJ='0000001-00.2025.4.03.0000'

def fixture(tmp_path):
    proposal=tmp_path/'proposta.txt';proposal.write_text('Proposta humana integral de teste.')
    autos=tmp_path/'autos.pdf';autos.write_bytes(b'arquivo de teste; cobertura declarada separadamente')
    def record(p):return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    row={'cnj':CNJ,'proposal_available':True,'capture_available':False,
         'capture_source':'texto fornecido pelo usuário','verified_local_artifacts':[record(proposal)],
         'autos_useful':True,'autos_artifacts':[record(autos)]}
    return {'current_process_scope':{'cnjs':[CNJ],'count':1},'case_material_gate_current':{'rows':[row],'scope_count':1}}

def row(cp):return cp['case_material_gate_current']['rows'][0]

def test_entry_does_not_require_receipt_before_creation(tmp_path):
    cp=fixture(tmp_path);out=cm.evaluate(cp,CNJ)
    assert out['can_create'] and out['action']=='eligible-create'
    assert out['independent_pje_capture_verified'] is None
    assert not out['receipt_declared']

def test_human_proposal_is_available_without_pje_capture(tmp_path):
    cp=fixture(tmp_path);row(cp)['independent_pje_capture_verified']=False
    assert cm.evaluate(cp,CNJ)['proposal_available']

def test_file_does_not_substitute_human_proposal_declaration(tmp_path):
    cp=fixture(tmp_path);row(cp)['proposal_available']=False
    assert cm.evaluate(cp,CNJ)['action']=='collect-before-create'

def test_missing_autos_declaration_is_unknown(tmp_path):
    cp=fixture(tmp_path);del row(cp)['autos_useful']
    out=cm.evaluate(cp,CNJ);assert not out['can_create'] and not out['autos_useful']
    assert out['coverage_confirmed'] is None

def test_existing_canonical_reuses_receipt_without_reading_claim(tmp_path):
    cp=fixture(tmp_path);row(cp).update(thread_id='canonical',delivery_reconciled=True)
    row(cp)['delivery_fingerprint']=cm.evaluate(cp,CNJ)['fingerprint']
    out=cm.evaluate(cp,CNJ);assert out['action']=='reuse-received' and not out['can_create']
    assert out['coverage_confirmed'] is None

def test_new_version_requires_complement_not_duplicate(tmp_path):
    cp=fixture(tmp_path);row(cp).update(thread_id='canonical',delivery_reconciled=True,delivery_fingerprint='older')
    assert cm.evaluate(cp,CNJ)['action']=='deliver-to-canonical'

def test_receipt_without_version_requests_reconciliation_not_resend(tmp_path):
    cp=fixture(tmp_path);row(cp).update(thread_id='canonical',delivery_reconciled=True)
    assert cm.evaluate(cp,CNJ)['action']=='verify-receipt-version'

def test_human_decision_change_invalidates_previous_receipt(tmp_path):
    cp=fixture(tmp_path);row(cp).update(thread_id='canonical',delivery_reconciled=True,human_decisions=['julgar'])
    row(cp)['delivery_fingerprint']=cm.evaluate(cp,CNJ)['fingerprint']
    row(cp)['human_decisions']=['diligência especificamente determinada']
    assert cm.evaluate(cp,CNJ)['action']=='deliver-to-canonical'

def test_missing_proposal_preserves_existing_human_choice(tmp_path):
    cp=fixture(tmp_path);row(cp).update(thread_id='canonical',proposal_available=False,human_decisions=['julgar com as perícias'])
    out=cm.evaluate(cp,CNJ);assert out['action']=='collect-for-canonical'
    assert out['human_decisions']==['julgar com as perícias']

def test_client_id_is_not_ready_canonical(tmp_path):
    cp=fixture(tmp_path);row(cp)['client_thread_id']='pending'
    assert cm.evaluate(cp,CNJ)['action']=='wait-thread-identity'

def test_changed_file_blocks_and_does_not_trust_recorded_hash_flag(tmp_path):
    cp=fixture(tmp_path);r=row(cp)['verified_local_artifacts'][0];r['recorded_hash_matches']=True
    Path(r['path']).write_text('outra versão')
    assert cm.evaluate(cp,CNJ)['action']=='reconcile'

def test_duplicate_current_identity_blocks(tmp_path):
    cp=fixture(tmp_path);cp['case_material_gate_current']['rows'].append(copy.deepcopy(row(cp)))
    assert cm.evaluate(cp,CNJ)['action']=='reconcile'

def test_historical_scope_does_not_admit_case(tmp_path):
    cp=fixture(tmp_path);cp['historic_scope']={'cnjs':['0000002-00.2024.4.03.0000']}
    assert not cm.evaluate(cp,'0000002-00.2024.4.03.0000')['can_create']

def test_organizational_block_is_separate(tmp_path):
    cp=fixture(tmp_path);row(cp)['organizational_block']=True
    assert cm.evaluate(cp,CNJ)['action']=='organizational-block'

def test_cli_does_not_change_checkpoint_or_material(tmp_path):
    cp=fixture(tmp_path);file=tmp_path/'checkpoint.json';file.write_text(json.dumps(cp))
    before={p:p.read_bytes() for p in tmp_path.iterdir()}
    run=subprocess.run([sys.executable,str(Path(cm.__file__)),'--checkpoint',str(file),'--cnj',CNJ],capture_output=True,text=True)
    assert run.returncode==0 and json.loads(run.stdout)['can_create']
    assert before=={p:p.read_bytes() for p in tmp_path.iterdir()}
