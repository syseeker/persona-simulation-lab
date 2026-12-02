"""Evidence can bypass GitHub rendering while preserving pinned, portable links."""
import pytest

from learning_lab.guide_sources import published_file_url


REVISION = '1' * 40


def test_github_evidence_uses_raw_content_with_literal_path_characters_escaped():
    assert published_file_url('https://GitHub.com/example/lab', REVISION,
                              'recordings/a space/100% ready#1.json') == (
        f'https://raw.githubusercontent.com/example/lab/{REVISION}/'
        'recordings/a%20space/100%25%20ready%231.json')
    assert published_file_url('https://github.com/example/lab', 'a' * 64,
                              'recordings/events.jsonl') == (
        f'https://raw.githubusercontent.com/example/lab/{"a" * 64}/recordings/events.jsonl')


@pytest.mark.parametrize('host', ['github.company.example', 'github.com.example'])
def test_other_hosts_keep_their_existing_blob_route(host):
    assert published_file_url(f'https://{host}/example/lab', REVISION, 'recordings/policy.yaml') == (
        f'https://{host}/example/lab/blob/{REVISION}/recordings/policy.yaml')


@pytest.mark.parametrize('revision', [None, '', 'main', 'a' * 39, 'a' * 41, 'a' * 65, 'a' * 40 + '?token=x'])
def test_evidence_urls_require_an_exact_commit_hash(revision):
    assert published_file_url('https://github.com/example/lab', revision, 'recordings/safe.json') is None


@pytest.mark.parametrize('repository', [None, 'http://github.com/example/lab',
    'https://user:secret@github.com/example/lab', 'https://github.com:443/example/lab',
    'https://github.com/example/lab?token=secret', 'https://github.com/example/lab#private',
    'https://github.com/example/lab/extra', 'https://github.com/../lab', 'https://bad host/example/lab'])
def test_repository_inputs_cannot_leak_credentials_or_change_the_file_target(repository):
    assert published_file_url(repository, REVISION, 'recordings/safe.json') is None


@pytest.mark.parametrize('relative', ['', '/private.json', '../private.json', 'a/../private.json',
    'a//private.json', 'a/./private.json', 'a\\private.json', 'a\nprivate.json'])
def test_evidence_paths_cannot_escape_or_inject_url_syntax(relative):
    assert published_file_url('https://github.com/example/lab', REVISION, relative) is None
