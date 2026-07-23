from s3do.core.profiles import get_profile

def test_3d_profile_exists():
    assert ".stl" in get_profile("3d").extensions
