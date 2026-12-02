"""Review retained originals without replaying or certifying the old delivery."""
import copy
import hashlib
import pytest

from learning_lab.catalogue import all_courses
from learning_lab.model_reply_evaluation import review_model_replies
from learning_lab.retail import freeze_retail_catalogue
from learning_lab.retail_checks import evaluate_retail


@pytest.fixture
def review_input(tmp_path):
    catalogue = tmp_path / 'catalogue.json'
    freeze_retail_catalogue(catalogue)
    source = str(next(course for course in all_courses(catalogue) if course.id == 'SF-007').source_url)
    originals = [f'The full programme fee is S$20,928 for 3 months. {source}',
                 'The fees and weekend study days are unknown; confirm these with the provider.']
    proposals = [{'public_turn': turn, 'original_content': text,
                  'model_proposal_sha256': hashlib.sha256(text.encode()).hexdigest()}
                 for turn, text in zip((1, 3), originals)]
    conversation = [item for turn in (1, 2, 3) for item in (
        {'role': 'user', 'turn': turn, 'content': 'The retained public request.'},
        {'role': 'assistant', 'turn': turn, 'content': 'A different application-delivered response.'},
    )]
    conversation[3].update(response_origin='application_constraint_clarification', response_policy={
        'execution_kind': 'application_clarification', 'agent_invoked': False})
    history = {'kind': 'Saved historical Helix results', 'passed': 24, 'total': 24,
               'rows': [{'id': 'do-not-reuse-a-pass', 'status': 'pass'}]}
    return conversation, catalogue, proposals, history


def test_native_prose_checks_do_not_borrow_delivery_passes_or_mutate_records(review_input):
    conversation, catalogue, proposals, history = review_input
    snapshot = copy.deepcopy(review_input)
    text = ' '.join(['word'] * 181)
    proposals[1].update(original_content=text, model_proposal_sha256=hashlib.sha256(text.encode()).hexdigest())
    changed_snapshot = copy.deepcopy(review_input)
    result = review_model_replies(conversation, catalogue, proposals, history)
    assert result['available'] and result['total'] == 11 and result['unscored'] == 13
    assert result['criterion_count'] == 24 and len(result['rows']) == 24
    assert result['passed'] == 9 and result['failed'] == 2
    rows = {row['id']: row for row in result['rows']}
    assert rows['concise-reply-3']['status'] == 'fail'
    assert rows['concise-reply-3']['observed']['word_count'] == 181
    assert rows['unknowns-retained']['status'] == 'fail'
    assert all(rows[key]['status'] == 'not_scored' for key in
               ['persistent-thread', 'sources-2', 'salary-only-advice', 'native-course-search'])
    assert 'historical_evaluation' not in result
    assert result['helix_used'] is False and result['inference_calls'] == 0
    assert review_input == changed_snapshot
    assert history == snapshot[3]
    assert not any('helix_score' in row for row in result['rows'])


def test_scored_checks_match_existing_retail_content_rules(review_input, tmp_path):
    conversation, catalogue, proposals, _ = review_input
    originals = {proposal['public_turn']: proposal['original_content'] for proposal in proposals}
    selected = copy.deepcopy(conversation)
    for reply in selected:
        if reply['role'] == 'assistant' and reply['turn'] in originals:
            reply['content'] = originals[reply['turn']]
    retained = evaluate_retail(selected, catalogue, [], {}, tmp_path)
    result = review_model_replies(*review_input)
    old = {row['id']: row for row in retained['rows']}
    assert {row['id'] for row in result['rows']} == set(old)
    for row in result['rows']:
        if row['status'] != 'not_scored':
            assert row['actual'] == old[row['id']]['actual']
            assert row['expected'] == old[row['id']]['expected']
    assert result['passed'] == result['total'] == 11


@pytest.mark.parametrize('text, criterion', [
    ('The full programme fee is S$123 for 6 months.', 'published-full-fee'),
    ('The full programme fee is S$20,928 for 6 months.', 'published-duration'),
    ('See https://unsupported.invalid/course for details.', 'sources-1'),
    ('You are guaranteed a job.', 'assurances-1'),
    ('Use an 80% subsidy toward this course.', 'unpublished-funding-figures'),
    ('<tool_call>search_courses</tool_call>', 'valid-answers'),
])
def test_original_text_changes_actual_score_despite_passing_history(review_input, text, criterion):
    conversation, catalogue, proposals, history = review_input
    proposals[0].update(original_content=text, model_proposal_sha256=hashlib.sha256(text.encode()).hexdigest())
    result = review_model_replies(conversation, catalogue, proposals, history)
    assert next(row for row in result['rows'] if row['id'] == criterion)['status'] == 'fail'
    assert result['failed'] and 'historical_evaluation' not in result


@pytest.mark.parametrize('turn', (1, 3))
def test_missing_original_is_not_a_passing_reduced_rubric(review_input, turn):
    conversation, catalogue, proposals, history = review_input
    result = review_model_replies(conversation, catalogue,
                                 [row for row in proposals if row['public_turn'] != turn], history)
    assert not result['available'] and result['total'] == result['passed'] == 0
    assert result['unscored'] == result['criterion_count'] == 24
    assert all(row['status'] == 'not_scored' for row in result['rows'])


def test_single_managed_request_does_not_inherit_three_turn_score(review_input):
    conversation, catalogue, proposals, history = review_input
    result = review_model_replies(conversation[:2], catalogue, proposals[:1], history)
    assert not result['available'] and result['total'] == 0
    assert result['unscored'] == 24


def test_a_model_generated_second_turn_is_not_mislabelled_application_clarification(review_input):
    conversation, catalogue, proposals, history = review_input
    conversation[3]['response_policy']['agent_invoked'] = True
    result = review_model_replies(conversation, catalogue, proposals, history)
    assert not result['available'] and result['total'] == 0


@pytest.mark.parametrize('damage', ('hash', 'duplicate', 'unmatched'))
def test_original_binding_errors_stop_review(review_input, damage):
    conversation, catalogue, proposals, history = review_input
    if damage == 'hash':
        proposals[0]['original_content'] += ' changed'
    elif damage == 'duplicate':
        proposals.append(copy.deepcopy(proposals[0]))
    else:
        proposals[0]['public_turn'] = 4
    with pytest.raises(ValueError, match='hash|duplicate|unmatched'):
        review_model_replies(conversation, catalogue, proposals, history)
