from splitstage import calc_split

def test_split_sums_to_total():
    parts = calc_split(100)
    assert [a for _, a in parts] == ["40.0000000", "30.0000000", "20.0000000", "10.0000000"]

def test_split_odd_amount():
    parts = calc_split(33.3333333)
    assert abs(sum(float(a) for _, a in parts) - 33.3333333) < 1e-7

if __name__ == "__main__":
    test_split_sums_to_total()
    test_split_odd_amount()
    print("tests passed")
