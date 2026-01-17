from utils.athena import query_athena

def test_athena_stub_smoke():
    # Without AWS creds this should not raise on function import
    assert callable(query_athena)
