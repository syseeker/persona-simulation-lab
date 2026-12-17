"""Read-only publication of saved final model prose, bound to public evidence.

The browser reader uses only immutable public recording packs and the reviewed
supplement. Private runs are read exclusively by the explicit offline exporter.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

from .guide_sources import _git, published_file_url, repository_url
from .model_reply_evaluation import review_model_replies
from .settings import ROOT, published_relative, recordings_base

SCHEMA = 'citizen-model-reply-review/v1'
NAME = 'model-reply-review.json'
REPRESENTATION = 'Sanitized saved final model replies; historical imports, not reruns.'
HASH = re.compile(r'[a-f0-9]{64}')
IDENTITY = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}')
PURPOSES = ('baseline', 'fixed-candidate', 'switchyard', 'capable-access',
            'available-fixed', 'available-switchyard', 'managed')


def digest(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def read_json(path: Path, expected: str | None = None):
    if (any(p.is_symlink() for p in (path, *path.parents)) or not path.is_file()
            or path.stat().st_size > 4 * 1024 * 1024):
        raise ValueError('Expected bounded regular model-reply evidence')
    body = path.read_bytes()
    if expected is not None and (not isinstance(expected, str) or not HASH.fullmatch(expected)
                                 or digest(body) != expected):
        raise ValueError('Model-reply evidence hash mismatch')
    return ([json.loads(line) for line in body.decode().splitlines() if line.strip()]
            if path.suffix == '.jsonl' else json.loads(body))


def safe_path(folder: Path, relative: str) -> Path:
    if not isinstance(relative, str) or '\\' in relative:
        raise ValueError('Invalid model-reply evidence path')
    value = PurePosixPath(relative)
    if value.is_absolute() or not value.parts or any(p in {'.', '..'} for p in value.parts):
        raise ValueError('Invalid model-reply evidence path')
    return folder.joinpath(*value.parts)


def _text(value: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 65536:
        raise ValueError('Saved final model text is missing or exceeds its bound')
    if re.search(r'-----BEGIN .*PRIVATE KEY-----|\b(?:nvapi-[A-Za-z0-9_-]{12,}|sk-[A-Za-z0-9_-]{24,})\b'
                 r'|<(?:think|analysis|reasoning)(?:\s|>)|/home/boonpingl/', value, re.I):
        raise ValueError('Refuse private material or reasoning in final model text')
    return value


def word_count(value: str) -> int:
    return sum(bool(re.search(r'\w', token)) for token in value.split())


def capture_row(captures: dict, requirement: str, condition_id: str, purpose: str) -> dict:
    rows = [row for row in captures['rows'] if row.get('id') == requirement
            and row.get('condition_id') == condition_id and row.get('purpose') == purpose]
    if len(rows) != 1:
        raise ValueError('Selected model-reply condition has missing or ambiguous captures')
    return rows[0]


def capture_file(folder: Path, row: dict, suffix: str):
    artifacts = [a for a in row['artifacts'] if a.get('access') == 'public'
                 and a.get('location', '').endswith(suffix)]
    if len(artifacts) != 1:
        raise ValueError('Model-reply public evidence is missing or ambiguous')
    item = artifacts[0]
    return read_json(safe_path(folder, item['location']), item['sha256'])


def public_conditions(root: Path, scenario_id: str, run_id: str) -> dict:
    """Resolve the complete same-run retail condition set from public packs."""
    if scenario_id != 'dreamjob' or not IDENTITY.fullmatch(run_id or '') or run_id in {'.', '..'}:
        raise ValueError('Invalid model-reply review identity')
    base = recordings_base(root)
    native = base / scenario_id / run_id
    captures_folder = base / 'captures' / scenario_id / run_id
    manifest = read_json(native / 'manifest.json')
    captures = read_json(captures_folder / 'manifest.json')
    if (manifest.get('schema') != 'citizen-recording/v1' or manifest.get('run_id') != run_id
            or manifest.get('scenario_id') != scenario_id or captures.get('run_id') != run_id
            or captures.get('scenario_id') != scenario_id):
        raise ValueError('Model-reply source pack identity mismatch')

    def recorded(name):
        sha = manifest.get('files', {}).get(name)
        if not sha:
            raise ValueError('Required model-reply recording file is absent')
        return read_json(native / name, sha)

    trace = recorded('trace.json')
    if trace.get('run', {}).get('run_id') != run_id or trace['run'].get('scenario_id') != scenario_id:
        raise ValueError('Model-reply trace identity mismatch')
    items = [{'condition_id': trace['run']['condition_id'], 'purpose': 'baseline',
              'conversation': recorded('public-conversation.json')}]
    for item in recorded('routing-comparison.json')['conditions']:
        items.append({'condition_id': item['condition_id'], 'purpose': item['label'],
                      'conversation': item['conversation']})
    managed = recorded('platform-condition.json')
    if managed.get('parent_run_id') != run_id:
        raise ValueError('Managed model reply belongs to a different run')
    items.append({'condition_id': managed['condition_id'], 'purpose': 'managed',
                  'conversation': [{'role': 'assistant', 'public_turn': 1, 'content': managed['reply'],
                                    'response_origin': managed['response_origin'],
                                    'response_policy': managed['response_policy']}]})
    if tuple(item['purpose'] for item in items) != PURPOSES or len({i['condition_id'] for i in items}) != len(items):
        raise ValueError('Expected exactly the reviewed retail baseline, five comparisons and managed condition')
    catalogue = native / 'catalogue-snapshot.json'
    recorded('catalogue-snapshot.json')
    for item in items:
        requirement = 'CAP-PLAT-05' if item['purpose'] == 'managed' else 'CAP-FAB-07'
        item['source_row'] = capture_row(captures, requirement, item['condition_id'], item['purpose'])
        item['decisions'] = capture_file(captures_folder, item['source_row'], 'retail-response-decisions.projection.jsonl')
        gateway = capture_row(captures, 'CAP-GW-02', item['condition_id'], item['purpose'])
        item['gateway'] = capture_file(captures_folder, gateway, 'gateway-calls.projection.jsonl')
    return {'native': native, 'captures_folder': captures_folder, 'manifest': manifest,
            'captures': captures, 'conditions': items, 'catalogue': catalogue}


def build_condition(item: dict, proposals: list, source: dict, catalogue: Path) -> dict:
    """Derive the public DTO; every displayed body retains an evidence hash."""
    originals = [a for a in item['source_row']['artifacts'] if a.get('access') == 'private'
                 and a.get('id') == source.get('source_artifact_id')
                 and a.get('sha256') == source.get('source_sha256')]
    if len(originals) != 1 or not HASH.fullmatch(source.get('source_sha256', '')):
        raise ValueError('Model replies do not match a same-condition captured original')
    expected_turns = [1] if item['purpose'] == 'managed' else [1, 3]
    if sorted(p.get('public_turn', -1) for p in proposals) != expected_turns:
        raise ValueError('Saved model proposals must cover exactly the executed advisor turns')
    proposal_by_turn = {}
    for proposal in proposals:
        content = _text(proposal.get('original_content'))
        if digest(content.encode()) != proposal.get('model_proposal_sha256'):
            raise ValueError('Saved model proposal text does not match its recorded hash')
        proposal_by_turn[proposal['public_turn']] = proposal
    calls = [r for r in item['gateway'] if r.get('role') == 'assistant'
             and r.get('status') == 'completed' and isinstance(r.get('selected_model'), str)]
    models = sorted({r['selected_model'] for r in calls})
    if not models:
        raise ValueError('No captured successful advisor model identity')
    turns = []
    for delivered in [r for r in item['conversation'] if r.get('role') == 'assistant']:
        turn = delivered.get('public_turn', delivered.get('turn'))
        policy = delivered.get('response_policy') or {}
        text = _text(delivered.get('content'))
        delivered_sha = digest(text.encode())
        decisions = [r for r in item['decisions'] if r.get('public_turn') == turn and r.get('status') == 'delivered']
        if len(decisions) != 1 or decisions[0].get('delivered_content_sha256') != delivered_sha:
            raise ValueError('Historical delivered reply does not match its captured decision')
        decision = decisions[0]
        if (policy.get('delivered_content_sha256') != delivered_sha
                or policy.get('model_proposal_sha256') != decision.get('model_proposal_sha256')):
            raise ValueError('Historical delivered response policy has inconsistent provenance')
        proposal = proposal_by_turn.get(turn)
        if proposal:
            if (decision.get('model_proposal_sha256') != proposal['model_proposal_sha256']
                    or decision.get('execution_kind') != 'native_agent' or decision.get('agent_invoked') is not True):
                raise ValueError('Model proposal does not match the same-turn native delivery decision')
            content = proposal['original_content']
            selected = sorted({r['selected_model'] for r in calls if r.get('public_turn') == turn})
            if not selected and any(r.get('public_turn') is not None for r in calls):
                raise ValueError('Missing same-turn advisor model identity')
            selected = selected or models
            origin, execution_kind = 'native_model_final_reply', 'native_agent'
        else:
            if (turn != 2 or decision.get('execution_kind') != 'application_clarification'
                    or decision.get('agent_invoked') is not False or decision.get('inference_calls') != 0
                    or delivered.get('response_origin') != 'application_constraint_clarification'
                    or policy.get('execution_kind') != 'application_clarification'
                    or policy.get('agent_invoked') is not False or policy.get('inference_calls') != 0
                    or decision.get('model_proposal_sha256') is not None):
                raise ValueError('An unexecuted advisor turn cannot acquire a model reply')
            content, selected = text, []
            origin, execution_kind = 'application_constraint_clarification', 'application_clarification'
        turns.append({'public_turn': turn, 'content': content, 'delivered_content': text,
                      'models': selected, 'execution_kind': execution_kind, 'response_origin': origin,
                      'delivered_response_origin': delivered.get('response_origin'),
                      'model_proposal_sha256': proposal['model_proposal_sha256'] if proposal else None,
                      'delivered_content_sha256': delivered_sha,
                      'original_word_count': word_count(content) if proposal else None,
                      'delivered_word_count': word_count(text), **source})
    if [t['public_turn'] for t in turns] != ([1] if item['purpose'] == 'managed' else [1, 2, 3]):
        raise ValueError('Historical conversation has incomplete or reordered public turns')
    return {'condition_id': item['condition_id'], 'purpose': item['purpose'], 'models': models,
            'model_identity_scope': 'Captured successful advisor gateway calls; no invented call-to-span join.',
            **source, 'turns': turns,
            'evaluation': review_model_replies(item['conversation'], catalogue, proposals)}


def companion(scenario_id: str, run_id: str, *, root: Path = ROOT) -> dict:
    empty = {'available': False, 'data': {}, 'artifacts': []}
    if scenario_id != 'dreamjob':
        return empty
    if not isinstance(run_id, str) or not IDENTITY.fullmatch(run_id) or run_id in {'.', '..'}:
        raise ValueError('Invalid model-reply review identity')
    folder = recordings_base(root) / 'model-reply-review' / scenario_id / run_id
    if not (folder / 'manifest.json').exists():
        return empty
    manifest = read_json(folder / 'manifest.json')
    evidence = public_conditions(root, scenario_id, run_id)
    if (manifest.get('schema') != SCHEMA or manifest.get('scenario_id') != scenario_id
            or manifest.get('run_id') != run_id
            or manifest.get('recording_manifest_sha256') != digest((evidence['native'] / 'manifest.json').read_bytes())
            or manifest.get('capture_manifest_sha256') != digest((evidence['captures_folder'] / 'manifest.json').read_bytes())
            or not isinstance(manifest.get('files'), dict) or set(manifest['files']) != {NAME}):
        raise ValueError('Model-reply supplement does not match the selected immutable packs')
    payload = read_json(folder / NAME, manifest['files'][NAME])
    if (payload.get('schema') != SCHEMA or payload.get('scenario_id') != scenario_id
            or payload.get('run_id') != run_id or not isinstance(payload.get('conditions'), list)
            or set(payload) != {'schema', 'scenario_id', 'run_id', 'representation',
                                'inference_calls_for_publication', 'conditions'}
            or payload.get('representation') != REPRESENTATION or payload.get('inference_calls_for_publication') != 0
            or len(payload['conditions']) != len(evidence['conditions'])):
        raise ValueError('Invalid model-reply review payload')
    for supplied, item in zip(payload['conditions'], evidence['conditions'], strict=True):
        source = {key: supplied.get(key) for key in ('source_artifact_id', 'source_sha256')}
        proposals = [{'public_turn': turn['public_turn'], 'original_content': turn['content'],
                      'model_proposal_sha256': turn['model_proposal_sha256']}
                     for turn in supplied.get('turns', []) if turn.get('execution_kind') == 'native_agent']
        if supplied != build_condition(item, proposals, source, evidence['catalogue']):
            raise ValueError('Model-reply review content differs from its same-condition evidence')
    relative = published_relative(folder / NAME, root).as_posix()
    repository, revision, url = repository_url(), _git('rev-parse', 'HEAD'), None
    if repository and revision and re.fullmatch(r'[a-f0-9]{40,64}', revision):
        try:
            body = subprocess.check_output(['git', 'show', f'{revision}:{relative}'], cwd=root,
                                           stderr=subprocess.DEVNULL, timeout=3)
            if digest(body) == manifest['files'][NAME]:
                url = published_file_url(repository, revision, relative)
        except (OSError, subprocess.SubprocessError):
            pass
    artifact = {'path': NAME, 'sha256': manifest['files'][NAME], 'url': url,
                'kind': 'sanitized-model-reply-supplement', 'privacy': 'projection',
                'producer': 'Explicit offline export of captured final model replies',
                'consumer': 'Read-only guide review', 'purpose': 'Original final model prose and historical delivery provenance',
                'status': 'exists', 'link_status': 'committed' if url else 'not-committed'}
    return {'available': True, 'data': {NAME: payload}, 'artifacts': [artifact]}
