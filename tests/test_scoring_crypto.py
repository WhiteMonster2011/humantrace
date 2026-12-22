import pytest
from app.scoring import evaluate_telemetry
from app.crypto import normalize_text, sha256_text, similarity

@pytest.mark.parametrize('t', [
 {'typed_chars':900,'pasted_chars':30,'intervals':[100,300,500]*10,'short_pauses':3,'backspaces':5,'active_seconds':300},
 {'typed_chars':100,'ime_chars':800,'ime_sessions':10,'intervals':[],'short_pauses':3,'active_seconds':500},
 {'typed_chars':300,'pasted_chars':300,'large_pastes':2,'intervals':[150]*20,'active_seconds':200},
 {'typed_chars':100,'pasted_chars':900,'critical_pastes':2,'burst_anomalies':2,'active_seconds':20},
 {'typed_chars':400,'intervals':[110]*30,'is_monotonic_bot':True,'active_seconds':80}])
def test_profiles(t): assert 0 <= evaluate_telemetry(t)['total_score'] <= 100

def test_bot_cap(): assert evaluate_telemetry({'typed_chars':400,'intervals':[110]*30,'is_monotonic_bot':True})['total_score'] < 40

def test_cjk(): assert evaluate_telemetry({'ime_chars':500,'ime_sessions':5,'active_seconds':600})['metrics']['manual_chars'] == 500

def test_small_paste(): assert evaluate_telemetry({'typed_chars':500,'pasted_chars':50,'small_pastes':1,'active_seconds':200})['total_score'] > 40

def test_burst(): assert 'danger' in [x['level'] for x in evaluate_telemetry({'typed_chars':100,'burst_anomalies':2})['flags']]

def test_normalize_crlf(): assert normalize_text('a\r\nb\r') == 'a\nb\n'

def test_normalize_trailing(): assert normalize_text('a  \nb') == 'a\nb'

def test_hash_stable(): assert sha256_text('a\r\n') == sha256_text('a\n')

def test_similarity(): assert similarity('abc','abc')[0] == 100
