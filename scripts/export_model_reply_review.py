"""Explicit offline publication of final retail model replies from saved captures.

Never executes an SDK, model, agent or deployment. Existing packs and private
originals stay unchanged. Only final prose, hashes and public review data leave
the private source; prompts, reasoning and arbitrary native payloads do not.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from learning_lab.guide_model_reply_review import (
    NAME, REPRESENTATION, SCHEMA, build_condition, capture_row, digest, public_conditions, read_json, safe_path,
)
from learning_lab.settings import ROOT


def export(run_id: str, *, root: Path = ROOT, run_root: Path | None = None) -> Path:
    evidence = public_conditions(root, 'dreamjob', run_id)
    original = (run_root or root / 'runs/journeys') / run_id
    state = read_json(original / 'run.json')
    if state.get('run_id') != run_id or state.get('scenario_id') != 'dreamjob' or state.get('status') != 'completed':
        raise ValueError('Select the completed same-run retail recording')
    private = read_json(original / 'capture-manifest.json')
    if evidence['captures'].get('source_manifest_sha256') != digest((original / 'capture-manifest.json').read_bytes()):
        raise ValueError('Private source manifest is not the source of the public capture pack')
    target = root / 'recordings/model-reply-review/dreamjob' / run_id
    if target.exists() or any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError('Model-reply publication is immutable; destination must be new and nonsymbolic')
    conditions = []
    for item in evidence['conditions']:
        requirement = 'CAP-PLAT-05' if item['purpose'] == 'managed' else 'CAP-FAB-07'
        row = capture_row(private, requirement, item['condition_id'], item['purpose'])
        sources = [a for a in row['artifacts'] if a.get('location', '').endswith('/retail-model-proposals.jsonl')]
        if len(sources) != 1:
            raise ValueError('Expected exactly one captured final-model proposal file')
        source = sources[0]
        captured = read_json(safe_path(original, source['location']), source['sha256'])
        # Publish only these three fields from private proposal rows. The common
        # builder checks each final text against unchanged public delivery hashes.
        proposals = [{key: proposal.get(key) for key in ('public_turn', 'original_content', 'model_proposal_sha256')}
                     for proposal in captured]
        conditions.append(build_condition(item, proposals,
            {'source_artifact_id': source['id'], 'source_sha256': source['sha256']}, evidence['catalogue']))
    payload = {'schema': SCHEMA, 'scenario_id': 'dreamjob', 'run_id': run_id,
               'representation': REPRESENTATION,
               'inference_calls_for_publication': 0, 'conditions': conditions}
    body = json.dumps(payload, indent=2, ensure_ascii=False) + '\n'
    manifest = {'schema': SCHEMA, 'scenario_id': 'dreamjob', 'run_id': run_id,
                'recording_manifest_sha256': digest((evidence['native'] / 'manifest.json').read_bytes()),
                'capture_manifest_sha256': digest((evidence['captures_folder'] / 'manifest.json').read_bytes()),
                'files': {NAME: digest(body.encode())},
                'notice': 'Offline export only. Existing recordings, source captures and evaluations remain unchanged.'}
    target.mkdir(parents=True)
    (target / NAME).write_text(body)
    (target / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id')
    print(export(parser.parse_args().run_id))
