"""Public execution inspection stays condition-scoped and never reads native I/O."""
import json
from urllib.parse import parse_qsl, urlparse

import pytest

from learning_lab import guide_execution as guide


def test_retail_baseline_accounting_does_not_include_comparison_calls(monkeypatch):
    monkeypatch.setattr(guide, '_phoenix_running', lambda: False)
    result = guide.execution('dreamjob', public_turn=1)
    assert result['condition']['purpose'] == 'baseline'
    assert result['usage']['summary']['calls'] == 16
    assert result['run_usage'] == {'calls': 42, 'scope': 'whole-run'}
    assert result['usage']['summary']['known_tokens'] == 27983
    assert result['condition_span_count'] == len(result['spans']) == 10
    assert result['correlation']['status'] == 'condition-only'
    assert result['inference_calls_for_inspection'] == 0
    assert result['coverage'][-1]['status'] == 'not-established'
    assert all('input.value' not in row and 'annotated_request' not in row for row in result['spans'])


def test_comparison_condition_uses_its_own_accounting():
    baseline = guide.execution('dreamjob')
    condition = next(c for c in baseline['conditions'] if c['purpose'] == 'fixed-candidate')
    result = guide.execution('dreamjob', condition['id'])
    assert result['condition']['id'] == condition['id']
    assert result['usage']['summary']['calls'] == 4
    assert len(result['spans']) == 10
    assert result['selected_turn'] is None
    with pytest.raises(ValueError, match='does not belong'):
        guide.execution('photography', condition['id'])


def test_application_clarification_has_no_native_subtree():
    result = guide.execution('dreamjob', public_turn='2')
    assert result['selected_turn']['execution_kind'] == 'application_clarification'
    assert result['selected_turn']['agent_invoked'] is False
    assert result['correlation']['status'] == 'application-only'
    assert result['spans'] == result['tools'] == []
    assert result['condition_span_count'] == 10
    assert result['usage']['scope'] == 'condition'
    assert result['usage']['summary']['calls'] == 16


@pytest.mark.parametrize('turn', [True, 0, 4, '01', '../2'])
def test_invalid_turns_are_rejected(turn):
    with pytest.raises(ValueError, match='public turn'):
        guide.execution('dreamjob', public_turn=turn)


def test_missing_usage_is_unknown_and_provider_fields_are_allowlisted():
    result = guide._usage([
        {'role': 'assistant', 'latency_ms': 12, 'usage': {'total_tokens': 15},
         'headers': {'authorization': 'private'}, 'request': 'private'},
        {'role': 'assistant', 'latency_ms': None, 'usage': None},
        {'role': 'judge', 'latency_ms': float('nan'), 'usage': {'total_tokens': -5}},
    ])
    assert result['summary']['calls'] == 3
    assert result['summary']['known_tokens'] == 15
    assert result['summary']['unknown_usage_calls'] == 2
    assert result['summary']['unknown_latency_calls'] == 2
    assert 'private' not in json.dumps(result)


def test_stopped_or_foreign_phoenix_is_not_advertised(tmp_path, monkeypatch):
    path = tmp_path / 'import-receipt.json'
    path.write_text(json.dumps({'schema': 'citizen-phoenix-import/v1', 'status': 'verified',
                               'conditions': [{'scenario_id': 'photography', 'run_id': 'run',
                                               'condition_id': 'condition', 'project_name': 'project',
                                               'url': 'http://127.0.0.1:6006/projects/project/traces',
                                               'trace_urls': []}]}))
    monkeypatch.setattr(guide, 'PHOENIX_RECEIPT', path)
    assert not guide._phoenix('photography', 'run', 'condition')['available']
    monkeypatch.setattr(guide, '_phoenix_running', lambda: True)
    assert guide._phoenix('photography', 'run', 'condition')['available']
    assert not guide._phoenix('photography', 'run', 'other-condition')['available']
    value = json.loads(path.read_text())
    value['conditions'][0]['url'] = 'https://external.invalid/trace'
    path.write_text(json.dumps(value))
    assert not guide._phoenix('photography', 'run', 'condition')['available']


def test_recording_reads_do_not_open_raw_run_paths(monkeypatch):
    original = guide.Path.read_bytes

    def published_only(path):
        assert '/runs/journeys/' not in str(path)
        return original(path)

    monkeypatch.setattr(guide.Path, 'read_bytes', published_only)
    result = guide.execution('boardgames', public_turn=1)
    assert len(result['spans']) == 14
    assert result['usage']['summary']['calls'] == 11


def phoenix_receipt(tmp_path, monkeypatch, conditions):
    path = tmp_path / 'import-receipt.json'
    path.write_text(json.dumps({'schema': 'citizen-phoenix-import/v1', 'status': 'verified',
                               'conditions': conditions}))
    monkeypatch.setattr(guide, 'PHOENIX_RECEIPT', path)
    monkeypatch.setattr(guide, '_phoenix_running', lambda: True)
    return path


def test_all_recorded_conditions_link_to_their_historical_days_including_managed_and_clarification(tmp_path, monkeypatch):
    inventories = [guide.guide_metadata.metadata(scenario) for scenario in ('photography', 'boardgames', 'dreamjob')]
    rows = [{'scenario_id': inventory['scenario_id'], 'run_id': inventory['run_id'],
             'condition_id': condition['id'], 'project_name': condition['id'],
             'url': f'http://127.0.0.1:6006/projects/{condition["id"]}/traces',
             'trace_urls': [f'http://127.0.0.1:6006/projects/{condition["id"]}/traces/native-trace']}
            for inventory in inventories for condition in inventory['conditions']]
    path = phoenix_receipt(tmp_path, monkeypatch, rows)
    receipt_before = path.read_bytes()
    span_count = 0
    for inventory in inventories:
        for condition in inventory['conditions']:
            result = guide.execution(inventory['scenario_id'], condition['id'])
            span_count += len(result['spans'])
            assert result['phoenix']['available']
            for url in [result['phoenix']['url'], *result['phoenix']['trace_urls']]:
                parsed = urlparse(url)
                assert parsed.netloc == '127.0.0.1:6006'
                assert parsed.path.startswith(f'/projects/{condition["id"]}/traces')
                assert dict(parse_qsl(parsed.query)) == {
                    'timeRangeStart': '2026-11-22T00:00:00Z', 'timeRangeEnd': '2026-11-23T00:00:00Z'}
    assert len(rows) == 9 and span_count == 94
    baseline_id = next(condition['id'] for condition in inventories[-1]['conditions']
                       if condition['purpose'] == 'baseline')
    baseline = next(row for row in rows if row['scenario_id'] == 'dreamjob' and row['condition_id'] == baseline_id)
    first = guide.execution('dreamjob', baseline['condition_id'], public_turn=1)
    clarification = guide.execution('dreamjob', baseline['condition_id'], public_turn=2)
    assert clarification['spans'] == [] and clarification['condition_span_count'] == 10
    assert clarification['phoenix'] == first['phoenix']
    assert path.read_bytes() == receipt_before


def test_fixed_range_replaces_rolling_range_and_preserves_project_and_trace_query_context(tmp_path, monkeypatch):
    project = 'http://127.0.0.1:6006/projects/project/traces'
    row = {'scenario_id': 'photography', 'run_id': 'run', 'condition_id': 'condition',
           'url': project + '?sort=latency&filter=a&filter=b&empty=&timeRangeKey=last24Hours&timeRangeStart=old#selected',
           'trace_urls': [project + '/trace-id?selectedSpan=span-1&timeRangeEnd=old&timeRangeKey=last7Days']}
    phoenix_receipt(tmp_path, monkeypatch, [row])
    result = guide._phoenix('photography', 'run', 'condition', [
        {'source': 'native-relay', 'started_at': '2026-11-22T00:30:00.123456789+08:00',
         'ended_at': '2026-11-22T01:00:00+08:00'}])
    for index, url in enumerate([result['url'], *result['trace_urls']]):
        parsed = urlparse(url)
        query = parse_qsl(parsed.query, keep_blank_values=True)
        assert dict(query)['timeRangeStart'] == '2026-11-21T00:00:00Z'
        assert dict(query)['timeRangeEnd'] == '2026-11-22T00:00:00Z'
        extras = [(key, value) for key, value in query if key not in {'timeRangeStart', 'timeRangeEnd'}]
        assert extras == ([('sort', 'latency'), ('filter', 'a'), ('filter', 'b'), ('empty', '')]
                          if index == 0 else [('selectedSpan', 'span-1')])
        assert parsed.path == urlparse([row['url'], *row['trace_urls']][index]).path
        assert parsed.fragment == ('selected' if index == 0 else '')


@pytest.mark.parametrize(('spans', 'expected'), [
    ([{'source': 'native-relay', 'started_at': '2026-11-22T23:59:59Z', 'ended_at': None}],
     ('2026-11-22T00:00:00Z', '2026-11-23T00:00:00Z')),
    ([{'source': 'native-helix-intake', 'started_at': '2026-11-22T12:15:11.247000'}],
     ('2026-11-22T00:00:00Z', '2026-11-23T00:00:00Z')),
    ([{'source': 'native-relay', 'started_at': '2026-11-22T23:30:00-02:00', 'ended_at': 'unknown'}],
     ('2026-11-23T00:00:00Z', '2026-11-24T00:00:00Z')),
    ([{'source': 'native-relay', 'started_at': '2026-11-22T12:00:00Z'},
      {'source': 'native-relay', 'started_at': '2026-11-23T12:00:00Z', 'ended_at': '2026-11-24T00:00:00Z'}],
     ('2026-11-22T00:00:00Z', '2026-11-25T00:00:00Z')),
    ([], None),
    ([{'source': 'native-relay', 'started_at': '2026-11-22T12:00:00', 'ended_at': 'invalid'}], None),
    ([{'source': 'native-helix-intake', 'started_at': '2026-11-22', 'ended_at': 123}], None),
    ([{'started_at': '2026-11-22T12:00:00+99:99'}], None),
    ([{'started_at': '9999-12-31T23:59:59Z'}], None),
    ([{'started_at': '0001-01-01T00:00:00+14:00'}], None),
])
def test_historical_range_uses_recorded_timezones_without_fabricating_missing_ends(spans, expected):
    before = json.dumps(spans)
    assert guide._historical_range(spans) == expected
    assert json.dumps(spans) == before


def test_missing_valid_times_keeps_the_existing_verified_url_without_inventing_dates(tmp_path, monkeypatch):
    base = 'http://127.0.0.1:6006/projects/project/traces'
    url = base + '?sort=latency'
    row = {'scenario_id': 'photography', 'run_id': 'run', 'condition_id': 'condition',
           'url': url, 'trace_urls': [base + '/trace-id?sort=latency']}
    phoenix_receipt(tmp_path, monkeypatch, [row])
    for spans in (None, [], [{'started_at': 'unknown', 'ended_at': None}]):
        result = guide._phoenix('photography', 'run', 'condition', spans)
        assert result['url'] == row['url'] and result['trace_urls'] == row['trace_urls']


@pytest.mark.parametrize('foreign', ['https://external.invalid/trace',
    'http://127.0.0.1:6006@external.invalid/trace', 'http://user@127.0.0.1:6006/trace'])
def test_time_range_never_makes_foreign_trace_urls_available(tmp_path, monkeypatch, foreign):
    row = {'scenario_id': 'photography', 'run_id': 'run', 'condition_id': 'condition',
           'url': 'http://127.0.0.1:6006/projects/project/traces', 'trace_urls': [foreign]}
    phoenix_receipt(tmp_path, monkeypatch, [row])
    assert not guide._phoenix('photography', 'run', 'condition', [
        {'source': 'native-relay', 'started_at': '2026-11-22T12:00:00Z'}])['available']
