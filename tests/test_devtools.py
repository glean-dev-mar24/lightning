import subprocess


TIMEOUT = 10
MKENCODED = 'devtools/mkencoded'
MKQUERY = 'devtools/mkquery'
CHAIN_HASH = '00' * 32


def run_devtool(args):
    return subprocess.run(
        args,
        timeout=TIMEOUT,
        capture_output=True,
        encoding='utf-8')


def test_mkencoded_encodes_raw_hex():
    response = run_devtool([MKENCODED, '00', 'deadbeef'])

    assert response.returncode == 0
    assert response.stderr == ''
    assert response.stdout == '00deadbeef\n'


def test_mkencoded_encodes_short_channel_ids():
    response = run_devtool([MKENCODED, '--scids', '00', '1x2x3'])

    assert response.returncode == 0
    assert response.stderr == ''
    assert response.stdout == '000000010000020003\n'


def test_mkencoded_rejects_unknown_encoding():
    response = run_devtool([MKENCODED, 'ff', 'deadbeef'])

    assert response.returncode == 1
    assert 'Unknown encoding 255' in response.stderr


def test_mkencoded_rejects_invalid_short_channel_id():
    response = run_devtool([MKENCODED, '--scids', '00', 'not-a-scid'])

    assert response.returncode == 1
    assert 'Invalid short_channel_id not-a-scid' in response.stderr


def test_mkquery_generates_gossip_timestamp_filter():
    response = run_devtool([
        MKQUERY,
        'gossip_timestamp_filter',
        CHAIN_HASH,
        '1',
        '2'])

    assert response.returncode == 0
    assert response.stderr == ''
    assert response.stdout == f'0109{CHAIN_HASH}0000000100000002\n'


def test_mkquery_generates_query_channel_range():
    response = run_devtool([
        MKQUERY,
        'query_channel_range',
        CHAIN_HASH,
        '1',
        '2'])

    assert response.returncode == 0
    assert response.stderr == ''
    assert response.stdout == f'0107{CHAIN_HASH}0000000100000002\n'


def test_mkquery_generates_query_short_channel_ids_from_mkencoded_output():
    encoded_scids = run_devtool([MKENCODED, '--scids', '00', '1x2x3'])
    assert encoded_scids.returncode == 0

    response = run_devtool([
        MKQUERY,
        'query_short_channel_ids',
        CHAIN_HASH,
        encoded_scids.stdout.strip()])

    assert response.returncode == 0
    assert response.stderr == ''
    assert response.stdout == f'0105{CHAIN_HASH}0009{encoded_scids.stdout.strip()}\n'


def test_mkquery_rejects_invalid_chain_hash():
    response = run_devtool([
        MKQUERY,
        'gossip_timestamp_filter',
        'ff',
        '1',
        '2'])

    assert response.returncode == 1
    assert 'Parsing chainhash' in response.stderr
