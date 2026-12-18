import hashlib
import json
from pathlib import Path
from typing import get_args

import httpx
import pytest

from learning_lab.experiment_cases import CasePack, CaseSelectionError, ProbeName, case_index, resolve_case
from scripts import generate_experiments


PACK = Path(__file__).resolve().parents[1] / 'src/learning_lab/assets/experiment-cases.json'


def test_reviewed_case_pack_is_scoped_to_the_registered_probes_and_pinned_bytes():
    index = case_index()
    assert index['pack_sha256'] == hashlib.sha256(PACK.read_bytes()).hexdigest()
    assert index['provenance']['source'] == 'authored'
    assert {row['probe'] for row in index['cases']} == set(get_args(ProbeName))
    assert all('situation' not in row for row in index['cases'])
    pack = CasePack.model_validate_json(PACK.read_bytes())
    generate_experiments.catalogue_references(pack)
    assert generate_experiments.markdown_index(pack, index['pack_sha256']) == (
        PACK.parents[3] / 'docs/experiment-cases.md').read_text()


def test_resolve_case_preserves_whole_words_and_handles_no_match():
    case = resolve_case('related-case', 'course installments')
    assert case['id'] == 'course-instalments'
    assert case['probe'] == 'general_open_ended'
    assert case['advisor_strategy']['id'] == 'clarify-first'
    assert case['pack_sha256'] == case_index()['pack_sha256']
    with pytest.raises(CaseSelectionError, match='No related prepared case.*Free flow'):
        resolve_case('related-case', 'underwater cartography')
    assert resolve_case('free-flow', 'Learn about stained glass')['goal'] == 'Learn about stained glass'


def test_review_rejects_wrong_probe_assets_and_dangling_dimensions():
    raw = json.loads(PACK.read_bytes())
    next(case for case in raw['cases'] if case['probe'] == 'sov_ai_facts')['probe_options']['fact_id'] = 'wrong'
    with pytest.raises(ValueError, match='wired into'):
        CasePack.model_validate(raw)
    raw = json.loads(PACK.read_bytes())
    raw['cases'][0]['advisor_strategy_id'] = 'unknown'
    with pytest.raises(ValueError, match='unknown situation, learner behaviour or advisor strategy'):
        CasePack.model_validate(raw)


def test_offline_generator_saves_inspectable_draft_with_generation_receipt(monkeypatch, tmp_path):
    raw = json.loads(PACK.read_bytes())
    del raw['provenance']
    intercepted = []

    def response(request):
        intercepted.append(request)
        return httpx.Response(200, json={'model': 'configured-demo-model', 'choices': [
            {'message': {'content': json.dumps(raw)}, 'finish_reason': 'stop'},
        ]})

    client = httpx.Client(transport=httpx.MockTransport(response))
    monkeypatch.setattr(generate_experiments.httpx, 'Client', lambda **_: client)
    monkeypatch.setattr(generate_experiments, 'role_endpoint', lambda role: ('https://design.invalid/v1', 'test', False))
    monkeypatch.setattr(generate_experiments, 'model_id', lambda role: 'configured-demo-model')
    pack = generate_experiments.generate('Assess help with course fees.', list(get_args(ProbeName)))
    output = tmp_path / 'pack.json'
    generate_experiments.save_pack(pack, output)
    assert pack.provenance.review == 'draft'
    assert pack.provenance.model == 'configured-demo-model'
    assert hashlib.sha256(output.read_bytes()).hexdigest() in output.with_suffix('.md').read_text()
    assert len(intercepted) == 1
    model_inputs = json.loads(json.loads(intercepted[0].content)['messages'][-1]['content'])
    assert set(model_inputs) == {'brief', 'probes', 'asset_options', 'frozen_catalogue', 'schema'}
    assert all('persona' not in course for course in model_inputs['frozen_catalogue'])
