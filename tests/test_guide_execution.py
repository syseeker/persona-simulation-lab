"""Public execution inspection stays condition-scoped and never reads native I/O."""
import copy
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
    assert result['condition_span_count'] == 10 and len(result['spans']) == 5
    assert result['correlation']['status'] == 'turn-linked'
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


@pytest.mark.parametrize(('purpose', 'third_spans', 'third_tools'), [
    ('baseline', 5, 1), ('fixed-candidate', 5, 1), ('capable-access', 8, 3), ('switchyard', 5, 1),
])
def test_core_conditions_link_each_turn_to_its_own_native_request_and_tools(purpose, third_spans, third_tools, monkeypatch):
    monkeypatch.setattr(guide, '_phoenix_running', lambda: False)
    conditions = guide.guide_metadata.metadata('dreamjob')['conditions']
    condition = next(c for c in conditions if c['purpose'] == purpose)
    whole = guide.execution('dreamjob', condition['id'])
    first, clarification, third = [guide.execution('dreamjob', condition['id'], public_turn=turn) for turn in (1, 2, 3)]
    assert [result['selected_turn']['number'] for result in (first, clarification, third)] == [1, 2, 3]
    assert len(first['spans']) == 5 and len(third['spans']) == third_spans
    assert [tool['name'] for tool in first['tools']] == ['get_course_details']
    assert [tool['name'] for tool in third['tools']] == ['search_courses'] * third_tools
    assert first['tools'][0]['arguments'] == {'course_id': 'SF-007'}
    assert all(tool['arguments']['budget_sgd'] == 3000 for tool in third['tools'])
    assert set(row['id'] for row in first['spans']).isdisjoint(row['id'] for row in third['spans'])
    assert {row['id'] for row in first['spans'] + third['spans']} == {row['id'] for row in whole['spans']}
    for turn, result in ((1, first), (3, third)):
        join = result['correlation']
        assert join['status'] == 'turn-linked' and join['public_turn'] == turn
        assert join['request_id'].startswith('request-')
        assert join['invocation_id'].startswith('invocation-') and join['runtime_id'].startswith('runtime-')
        roots = [row for row in result['spans'] if row['id'] in join['root_scope_ids']]
        assert len(roots) == 1 and roots[0]['name'] == 'deepagents-request'
        assert roots[0]['parent_id'] == join['thread_id'] and roots[0]['parent_available'] is False
        assert set(join['tool_scope_ids']) == {tool['scope_uuid'] for tool in result['tools']}
        assert result['usage'] == whole['usage'] and result['condition_span_count'] == len(whole['spans'])
        assert result['phoenix'] == whole['phoenix'] and result['inference_calls_for_inspection'] == 0
        assert {row['id']: row['started_at'] for row in result['spans']} == {
            row['id']: row['started_at'] for row in whole['spans'] if row['id'] in {s['id'] for s in result['spans']}}
    assert first['correlation']['request_id'] != third['correlation']['request_id']
    assert first['correlation']['invocation_id'] != third['correlation']['invocation_id']
    assert first['selected_turn']['input'] != third['selected_turn']['input']
    assert clarification['spans'] == clarification['tools'] == []
    assert clarification['correlation']['status'] == 'application-only'
    assert clarification['selected_turn']['agent_invoked'] is False
    assert clarification['usage'] == whole['usage']


def test_mistral_third_turn_keeps_all_three_observed_search_results():
    condition = next(c for c in guide.guide_metadata.metadata('dreamjob')['conditions'] if c['purpose'] == 'capable-access')
    result = guide.execution('dreamjob', condition['id'], public_turn=3)
    assert {tool['scope_uuid'] for tool in result['tools']} == {
        '01a2032c-12bb-7421-b254-9d2af23de0cd', '01a2032c-12bb-7421-b254-9d3834df00ba',
        '01a2032c-8e65-7163-a161-3b5c02893c90'}
    assert len(result['tools']) == 3
    assert any(tool.get('result', {}).get('matches') == [] for tool in result['tools'])
    assert sum(bool(tool.get('result', {}).get('matches')) for tool in result['tools']) == 2


def test_managed_condition_has_only_its_own_single_saved_turn():
    condition = next(c for c in guide.guide_metadata.metadata('dreamjob')['conditions'] if c['purpose'] == 'managed')
    result = guide.execution('dreamjob', condition['id'], public_turn=1)
    assert result['selected_turn']['number'] == 1
    assert result['selected_turn']['input'] is None
    assert len(result['spans']) == 12 and result['correlation']['status'] == 'condition-only'
    for turn in (2, 3):
        with pytest.raises(ValueError, match='no such public turn'):
            guide.execution('dreamjob', condition['id'], public_turn=turn)


@pytest.mark.parametrize('change', ['request', 'thread', 'turn', 'runtime', 'missing', 'missing-anchor'])
def test_missing_or_conflicting_public_joins_remain_explicitly_condition_scoped(monkeypatch, change):
    original = guide._published

    def changed(inventory, cid, requirement):
        rows = copy.deepcopy(original(inventory, cid, requirement))
        if requirement == 'CAP-FAB-06':
            if change == 'request':
                rows[0]['result']['request_id'] = 'different-request'
            elif change == 'thread':
                rows[0]['thread_id'] = 'different-thread'
            elif change == 'turn':
                rows[0]['turn'] = 3
            elif change == 'runtime':
                rows[0]['result']['output']['runtime_id'] = 'different-runtime'
            elif change == 'missing':
                rows = []
        if change == 'missing-anchor' and requirement == 'CAP-REL-02':
            rows[0]['scopes'] = [s for s in rows[0]['scopes'] if s['category'] != 'tool']
        return rows

    monkeypatch.setattr(guide, '_published', changed)
    result = guide.execution('dreamjob', public_turn=1)
    assert result['correlation']['status'] == 'condition-only'
    assert len(result['spans']) == result['condition_span_count']
    assert result['selected_turn']['number'] == 1
    assert 'No per-turn' in result['correlation']['explanation']


def test_shared_request_roots_never_claim_turn_specific_execution(monkeypatch):
    original = guide._condition_conversation

    def shared(trace, run_id, condition):
        rows = copy.deepcopy(original(trace, run_id, condition))
        replies = [row for row in rows if row['role'] == 'assistant']
        replies[2]['response_policy']['native_tool_evidence'] = replies[0]['response_policy']['native_tool_evidence']
        return rows

    monkeypatch.setattr(guide, '_condition_conversation', shared)
    result = guide.execution('dreamjob', public_turn=1)
    assert result['correlation']['status'] == 'condition-only'
    assert len(result['spans']) == 10


def test_turn_join_uses_recorded_ids_even_if_record_order_changes(monkeypatch):
    original = guide._published

    def reordered(inventory, cid, requirement):
        rows = copy.deepcopy(original(inventory, cid, requirement))
        rows.reverse()
        if requirement == 'CAP-REL-02':
            for row in rows:
                row['scopes'].reverse()
                row['tools'].reverse()
        return rows

    monkeypatch.setattr(guide, '_published', reordered)
    first, third = [guide.execution('dreamjob', public_turn=turn) for turn in (1, 3)]
    assert first['correlation']['status'] == third['correlation']['status'] == 'turn-linked'
    assert [tool['name'] for tool in first['tools']] == ['get_course_details']
    assert [tool['name'] for tool in third['tools']] == ['search_courses']
    assert len(first['spans']) == len(third['spans']) == 5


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
    for condition in inventories[-1]['conditions']:
        if condition['purpose'] not in {'baseline', 'fixed-candidate', 'capable-access', 'switchyard'}:
            continue
        views = [guide.execution('dreamjob', condition['id'], public_turn=turn) for turn in (1, 2, 3)]
        assert views[0]['phoenix'] == views[1]['phoenix'] == views[2]['phoenix']
        assert all(view['phoenix']['available'] for view in views)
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
