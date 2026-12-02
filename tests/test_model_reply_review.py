"""Final model prose is reviewable without private-run access or replay."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil

import pytest

from learning_lab import guide_model_reply_review as review
from learning_lab.settings import ROOT

RUN = '8ce3ace2-0bb4-46f7-898c-795bc7da4794'
RELATIVE = Path('recordings/model-reply-review/dreamjob') / RUN
spec = importlib.util.spec_from_file_location('model_reply_exporter', ROOT / 'scripts/export_model_reply_review.py')
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


@pytest.fixture
def public_root(tmp_path):
    for relative in [Path('recordings/dreamjob') / RUN, Path('recordings/captures/dreamjob') / RUN, RELATIVE]:
        shutil.copytree(ROOT / relative, tmp_path / relative)
    return tmp_path


def payload(root):
    return json.loads((root / RELATIVE / review.NAME).read_text())


def rewrite_payload(root, value):
    write(root / RELATIVE / review.NAME, value)
    manifest = json.loads((root / RELATIVE / 'manifest.json').read_text())
    manifest['files'][review.NAME] = review.digest((root / RELATIVE / review.NAME).read_bytes())
    write(root / RELATIVE / 'manifest.json', manifest)


def test_all_saved_originals_use_actual_models_and_preserve_delivery_provenance():
    result = review.companion('dreamjob', RUN)
    data = result['data'][review.NAME]
    conditions = data['conditions']
    assert tuple(c['purpose'] for c in conditions) == review.PURPOSES
    assert sum(t['execution_kind'] == 'native_agent' for c in conditions for t in c['turns']) == 13
    assert sum(t['execution_kind'] == 'application_clarification' for c in conditions for t in c['turns']) == 6
    assert [[t['original_word_count'] for t in c['turns']] for c in conditions] == [
        [164, None, 237], [165, None, 165], [138, None, 140], [175, None, 172],
        [87, None, 122], [99, None, 134], [158]]
    assert conditions[1]['models'] == ['openai/minimaxai/minimax-m3.1-flash']
    assert conditions[3]['models'] == ['openai/mistralai/mistral-large-4-1t-a52b']
    assert conditions[0]['evaluation']['passed'] == 10
    assert conditions[0]['evaluation']['failed'] == 1
    assert all(c['evaluation']['passed'] == 11 for c in conditions[1:6])
    assert conditions[6]['evaluation']['available'] is False
    for condition in conditions:
        assert 'historical_evaluation' not in condition['evaluation']
        for turn in condition['turns']:
            assert review.digest(turn['delivered_content'].encode()) == turn['delivered_content_sha256']
            if turn['execution_kind'] == 'native_agent':
                assert review.digest(turn['content'].encode()) == turn['model_proposal_sha256']
                assert turn['content'] != turn['delivered_content']
            else:
                assert turn['models'] == [] and turn['model_proposal_sha256'] is None
                assert turn['content'] == turn['delivered_content']
                assert turn['response_origin'] == 'application_constraint_clarification'
    assert data['inference_calls_for_publication'] == 0


def test_reader_never_reads_private_runs(public_root, monkeypatch):
    original = review.read_json
    seen = []

    def checked(path, expected=None):
        assert path.is_relative_to(public_root / 'recordings')
        seen.append(path)
        return original(path, expected)

    monkeypatch.setattr(review, 'read_json', checked)
    assert review.companion('dreamjob', RUN, root=public_root)['available']
    assert seen and not (public_root / 'runs').exists()


@pytest.mark.parametrize('mutation', [
    lambda p: p.update(run_id='different'),
    lambda p: p.update(private_prompt='must never be returned'),
    lambda p: p['conditions'][0].update(condition_id=p['conditions'][1]['condition_id']),
    lambda p: p['conditions'][0].update(models=p['conditions'][1]['models']),
    lambda p: p['conditions'][0].update(source_sha256='0' * 64),
    lambda p: p['conditions'][0]['turns'][0].update(content='Invented replacement'),
    lambda p: p['conditions'][0]['turns'][0].update(delivered_content='Different delivered response'),
    lambda p: p['conditions'][0]['turns'][1].update(execution_kind='native_agent'),
    lambda p: p['conditions'][0]['evaluation'].update(passed=24, total=24),
    lambda p: p['conditions'].reverse(),
])
def test_rehashed_tampering_cannot_change_identity_content_model_or_score(public_root, mutation):
    value = payload(public_root)
    mutation(value)
    rewrite_payload(public_root, value)
    with pytest.raises(ValueError):
        review.companion('dreamjob', RUN, root=public_root)


def test_modified_pack_manifest_and_symbolic_payload_are_rejected(public_root):
    target = public_root / RELATIVE / review.NAME
    content = target.read_bytes()
    target.unlink()
    destination = public_root / 'elsewhere.json'
    destination.write_bytes(content)
    target.symlink_to(destination)
    with pytest.raises(ValueError, match='regular'):
        review.companion('dreamjob', RUN, root=public_root)
    target.unlink()
    target.write_bytes(content)
    manifest = public_root / 'recordings/dreamjob' / RUN / 'manifest.json'
    manifest.write_text(manifest.read_text() + ' ')
    with pytest.raises(ValueError, match='immutable packs'):
        review.companion('dreamjob', RUN, root=public_root)


@pytest.mark.parametrize('path', ['/tmp/outside.json', '../outside.json', 'a/../../outside', 'a\\outside'])
def test_capture_paths_cannot_escape_root(tmp_path, path):
    with pytest.raises(ValueError):
        review.safe_path(tmp_path, path)


@pytest.mark.parametrize('text', ['<think>Private reasoning</think>', 'nvapi-' + 'a' * 32,
                                  '-----BEGIN RSA PRIVATE KEY-----', '/home/boonpingl/private'])
def test_final_text_rejects_credentials_reasoning_and_private_paths(text):
    with pytest.raises(ValueError, match='private material'):
        review._text(text)


def prepare_private_fixture(root):
    """Construct captured inputs from published texts; CI needs no private run."""
    data = payload(root)
    shutil.rmtree(root / RELATIVE)
    captures_path = root / 'recordings/captures/dreamjob' / RUN / 'manifest.json'
    captures = json.loads(captures_path.read_text())
    private_rows = []
    for condition in data['conditions']:
        requirement = 'CAP-PLAT-05' if condition['purpose'] == 'managed' else 'CAP-FAB-07'
        row = review.capture_row(captures, requirement, condition['condition_id'], condition['purpose'])
        original = next(a for a in row['artifacts'] if a.get('id') == condition['source_artifact_id'])
        proposals = [{'public_turn': t['public_turn'], 'original_content': t['content'],
                      'model_proposal_sha256': t['model_proposal_sha256'],
                      'private_prompt': 'Not for publication', 'reasoning': 'Never export this field'}
                     for t in condition['turns'] if t['execution_kind'] == 'native_agent']
        relative = condition['condition_id'] + '/retail-model-proposals.jsonl'
        path = root / 'runs/journeys' / RUN / relative
        path.parent.mkdir(parents=True)
        path.write_text(''.join(json.dumps(p) + '\n' for p in proposals))
        original['sha256'] = review.digest(path.read_bytes())
        private_rows.append({'id': requirement, 'condition_id': condition['condition_id'],
                             'purpose': condition['purpose'],
                             'artifacts': [{**original, 'location': relative}]})
    source_manifest = root / 'runs/journeys' / RUN / 'capture-manifest.json'
    write(source_manifest, {'rows': private_rows})
    captures['source_manifest_sha256'] = review.digest(source_manifest.read_bytes())
    write(captures_path, captures)
    write(source_manifest.parent / 'run.json', {'run_id': RUN, 'scenario_id': 'dreamjob', 'status': 'completed'})
    return data


def test_explicit_offline_export_is_sanitized_hash_bound_and_immutable(public_root):
    before_native = {p: review.digest(p.read_bytes()) for p in
                     (public_root / 'recordings/dreamjob' / RUN).iterdir() if p.is_file()}
    expected = prepare_private_fixture(public_root)
    target = exporter.export(RUN, root=public_root)
    value = payload(public_root)
    assert len(value['conditions']) == 7
    assert all(new['turns'] == [{**turn, 'source_sha256': new['source_sha256']} for turn in old['turns']]
               for new, old in zip(value['conditions'], expected['conditions'], strict=True))
    assert 'Not for publication' not in (target / review.NAME).read_text()
    assert 'Never export this field' not in (target / review.NAME).read_text()
    assert review.companion('dreamjob', RUN, root=public_root)['available']
    assert all(review.digest(p.read_bytes()) == sha for p, sha in before_native.items())
    with pytest.raises(ValueError, match='immutable'):
        exporter.export(RUN, root=public_root)


def test_export_rejects_private_source_hash_mismatch_before_creating_destination(public_root):
    prepare_private_fixture(public_root)
    source = next((public_root / 'runs/journeys' / RUN).glob('*/retail-model-proposals.jsonl'))
    source.write_text(source.read_text() + ' ')
    with pytest.raises(ValueError, match='hash mismatch'):
        exporter.export(RUN, root=public_root)
    assert not (public_root / RELATIVE).exists()


def test_absent_supplement_is_explicit_and_other_scenarios_are_unchanged(tmp_path):
    assert review.companion('dreamjob', RUN, root=tmp_path) == {'available': False, 'data': {}, 'artifacts': []}
    assert review.companion('photography', 'unrelated', root=tmp_path)['available'] is False
    with pytest.raises(ValueError, match='identity'):
        review.companion('dreamjob', '../escape', root=tmp_path)


def test_lesson_context_exposes_supplement_without_replacing_immutable_trace():
    from learning_lab.guide_lessons import lesson_context
    value = lesson_context('dreamjob')
    supplement = value['context'][review.NAME]
    delivered = next(r for r in value['trace']['conversation'] if r['role'] == 'assistant')
    original = supplement['conditions'][0]['turns'][0]
    assert delivered['content'] == original['delivered_content']
    assert delivered['content'] != original['content']
    assert value['inference_calls_for_inspection'] == 0
