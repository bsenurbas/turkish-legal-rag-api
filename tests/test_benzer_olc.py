from scripts.benzer_olc import separates


def test_threshold_exists_only_when_groups_do_not_overlap():
    assert separates([0.95, 0.90], [0.80, 0.70])
    assert not separates([0.95, 0.75], [0.80, 0.70])
