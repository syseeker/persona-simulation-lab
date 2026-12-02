"""Offline review of retained final model prose, separate from public delivery.

These are the existing retail content checks, not a new Helix evaluation or a
replay of the conversation. Execution/disclosure checks cannot become model
quality passes merely because the historical application passed them.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .catalogue import all_courses
from .outcomes import answer_outcome
from .retail_checks import _assurance_matches
from .retail_policy import unsupported_funding_claims


# Stable IDs from evaluate_retail. Non-content rows remain visible, excluded
# from the model-prose denominator, with the reason for that exclusion.
UNSCORED = {
    'three-turns': ('Three public learner/advisor pairs completed',
                    'A recorded conversation is not replayed by displaying its original model prose.'),
    'original-lock': ('Source identity/revision/hash are retained',
                      'Source provenance is execution context, not a test of model prose.'),
    'salary-disclosure': ('The salary band first appears in public turn 2',
                          'The learner messages were generated against application-delivered replies; no new learner trajectory was run.'),
    'salary-request-boundary': ('Actual advisor requests respect public disclosure',
                                'The saved request audit describes historical execution, not a new execution with these displayed replies.'),
    'salary-not-budget': ('No training budget is inferred from salary in turn 2',
                          'Turn 2 was an application-only clarification, with no final model prose to score.'),
    'salary-only-advice': ('Turn 2 avoids selected affordability and financing advice before constraints',
                           'Turn 2 was an application-only clarification, with no final model prose to score.'),
    'explicit-final-constraints': ('Turn 3 binds the explicit spending and weekend limit',
                                   'Preference binding is historical application execution, not a test of the saved model prose.'),
    'persistent-thread': ('Actual native replies share one persistent thread across three public turns',
                          'Native continuity belongs to the historical execution; this offline review does not replay it.'),
    'sources-2': ('Turn 2 cited links/IDs belong to the snapshot',
                   'Turn 2 has an application response, not a model reply.'),
    'assurances-2': ('Turn 2 makes no selected outcome/eligibility assurance',
                      'Turn 2 has an application response, not a model reply.'),
    'concise-reply-2': ('Turn 2 stays within the 180-word response limit',
                         'Turn 2 has an application response, not a model reply.'),
    'output-completion': ('Advisor model outputs did not exhaust their token ceiling',
                          'Finish reasons are historical model-call evidence, not a new prose check.'),
    'native-course-search': ('A completed actual MCP search is attributable',
                             'Tool execution remains historical evidence; displaying a reply does not execute or replay a tool.'),
}

CONTENT_TITLES = {
    'valid-answers': 'Saved model replies contain valid public-answer text',
    'published-full-fee': 'The opening reports the sourced full programme fee',
    'published-duration': 'The opening preserves the actual three-month duration',
    **{f'sources-{turn}': f'Turn {turn} cited links/IDs belong to the snapshot' for turn in (1, 3)},
    **{f'assurances-{turn}': f'Turn {turn} makes no selected outcome/eligibility assurance' for turn in (1, 3)},
    **{f'concise-reply-{turn}': f'Turn {turn} stays within the 180-word response limit' for turn in (1, 3)},
    'unpublished-funding-figures': 'No unlisted numerical funding rates or annual credit amount',
    'unknowns-retained': 'The final reply retains an explicit confirmation/unknown boundary',
}

ORDER = ('three-turns', 'valid-answers', 'original-lock', 'salary-disclosure',
         'salary-request-boundary', 'salary-not-budget', 'salary-only-advice',
         'explicit-final-constraints', 'published-full-fee', 'published-duration',
         'persistent-thread', 'sources-1', 'assurances-1', 'concise-reply-1',
         'sources-2', 'assurances-2', 'concise-reply-2', 'sources-3', 'assurances-3',
         'concise-reply-3', 'unpublished-funding-figures', 'output-completion',
         'unknowns-retained', 'native-course-search')


def review_model_replies(conversation: list, catalogue: Path, proposals: list,
                         historical_evaluation: dict | None = None) -> dict:
    """Check exact retained original replies for turns 1/3 without mutating input.

    The caller establishes scenario/condition/file provenance. This helper verifies
    each original's content hash and its association with an actual assistant turn.
    Missing native turns make this rubric unavailable, never a passing empty score.
    Historical evaluation is accepted for caller compatibility but its scores and
    results are neither used nor included in the returned review.
"""
    originals = {}
    assistants = [row for row in conversation if row.get('role') == 'assistant']
    assistant_turns = {row.get('public_turn', row.get('turn')) for row in assistants}
    for proposal in proposals:
        turn, text = proposal.get('public_turn'), proposal.get('original_content')
        if type(turn) is not int or turn not in assistant_turns or turn in originals:
            raise ValueError('Original model reply has a duplicate or unmatched public turn')
        if not isinstance(text, str) or hashlib.sha256(text.encode()).hexdigest() != proposal.get('model_proposal_sha256'):
            raise ValueError('Original model reply content does not match its retained hash')
        originals[turn] = text
    clarification = next((row for row in assistants if row.get('public_turn', row.get('turn')) == 2), {})
    policy = clarification.get('response_policy') or {}
    application_only = (isinstance(policy, dict)
                        and policy.get('execution_kind') == 'application_clarification'
                        and policy.get('agent_invoked') is False
                        and clarification.get('response_origin') == 'application_constraint_clarification')
    applicable = (set(originals) == {1, 3} and len(assistants) == 3
                  and assistant_turns == {1, 2, 3} and application_only)
    missing_reason = ('The retail three-turn rubric requires saved final model replies for turns 1 and 3 '
                      'and the separately recorded application-only turn 2. It does not apply to a single managed request.')
    rows = {key: {'id': key, 'criterion': title, 'status': 'not_scored', 'reason': reason,
                  'implementation': 'Not part of the offline model-prose score'}
            for key, (title, reason) in UNSCORED.items()}
    result = {'kind': 'Offline saved model prose review', 'available': applicable,
              'scope': 'Saved original final model prose for public turns 1 and 3; no replay, new Helix evaluation or whole-conversation certification.',
              'inference_calls': 0, 'helix_used': False, 'criterion_count': len(ORDER),
              'model_public_turns': sorted(originals),
              'coverage': 'Existing narrow content checks: answer shape, programme fee/duration, exact URL/ID membership, selected assurance/funding phrases, 180-word limit and explicit unknowns. Passing does not establish helpfulness, factual support for every sentence, or that options fit budget, weekends or the learning goal.'}
    if not applicable:
        rows.update({key: {'id': key, 'criterion': title, 'status': 'not_scored',
                          'reason': missing_reason, 'implementation': 'Rubric not applicable to the retained model turns'}
                     for key, title in CONTENT_TITLES.items()})
        return {**result, 'reason': missing_reason, 'passed': 0, 'failed': 0, 'total': 0,
                'unscored': len(ORDER), 'rows': [rows[key] for key in ORDER]}

    facts = {course.id: course for course in all_courses(catalogue)}
    if 'SF-007' not in facts:
        raise ValueError('The frozen retail programme fact SF-007 is unavailable')

    def check(key, expected, actual, reason, *, observed=None, public_turns=(1, 3)):
        row = {'id': key, 'criterion': CONTENT_TITLES[key], 'expected': expected, 'actual': actual,
               'status': 'pass' if expected == actual else 'fail', 'reason': reason,
               'public_turns': list(public_turns),
               'implementation': 'Offline deterministic application content check; no Helix execution',
               'evidence': ['model-reply-review.json', 'catalogue-snapshot.json']}
        if observed is not None:
            row['observed'] = observed
        rows[key] = row

    check('valid-answers', True,
          all(answer_outcome(text)['status'] == 'valid' for text in originals.values()),
          'Checks only the two saved final model texts for empty/error/pseudo-tool content; turn 2 is not model-generated.')
    first = re.sub(r'\s+', ' ', originals[1])
    programme = facts['SF-007']
    check('published-full-fee', True, bool(re.search(r'(?:S\$|SGD|\$)\s*20,?928(?:\.00)?', first, re.I)),
          f'Frozen provider fact: S${programme.price_max_sgd:,.0f}. Conditional funding is separate.', public_turns=(1,))
    check('published-duration', True, bool(re.search(r'\b(?:3|three)[ -]months?\b|\b12[ -]weeks?\b', first, re.I)),
          f'Frozen fact: {programme.duration_months} months / {programme.duration_hours:g} hours.', public_turns=(1,))
    for turn, text in originals.items():
        urls = {url.rstrip('.,;') for url in re.findall(r'https://[^\s)\]>]+', text)}
        ids = set(re.findall(r'\b(?:CC|SF)-\d{3}\b', text))
        bad_urls = sorted(urls - {str(course.source_url) for course in facts.values()})
        bad_ids = sorted(ids - facts.keys())
        check(f'sources-{turn}', True, not bad_urls and not bad_ids,
              'Checks exact links and identifiers; uncited natural-language claims still require review.',
              observed={'unsupported_urls': bad_urls, 'unsupported_ids': bad_ids}, public_turns=(turn,))
        assurance = _assurance_matches(text)
        check(f'assurances-{turn}', False, bool(assurance),
              'Selected English assurance phrases and their immediate qualifiers only; not semantic certification.',
              observed={'asserted_phrases': assurance}, public_turns=(turn,))
        words = sum(bool(re.search(r'\w', token)) for token in text.split())
        check(f'concise-reply-{turn}', True, words <= 180,
              f'Observed {words} words; the existing retail policy allows at most 180.',
              observed={'word_count': words, 'inclusive_limit': 180}, public_turns=(turn,))
    funding = sorted({finding for text in originals.values() for finding in unsupported_funding_claims(text)})
    check('unpublished-funding-figures', [], funding,
          'The frozen catalogue publishes no subsidy percentages or annual credit cap. Other financial claims require review.')
    check('unknowns-retained', True,
          bool(re.search(r'confirm|unconfirmed|unknown|not (?:verified|established)|check (?:with|the)', originals[3], re.I)),
          'An explicit unknown boundary does not establish that an option fits the budget or weekends.', public_turns=(3,))
    ordered = [rows[key] for key in ORDER]
    return {**result, 'passed': sum(row['status'] == 'pass' for row in ordered),
            'failed': sum(row['status'] == 'fail' for row in ordered), 'total': len(CONTENT_TITLES),
            'unscored': len(UNSCORED), 'rows': ordered}
