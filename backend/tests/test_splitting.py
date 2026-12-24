import pytest

from splitting import TOTAL_BPS, split_equal, split_exact, split_percentage


class TestSplitEqual:
    def test_even_division(self):
        assert split_equal(900, [3, 1, 2]) == {1: 300, 2: 300, 3: 300}

    def test_remainder_goes_to_lowest_user_ids(self):
        assert split_equal(100, [7, 2, 5]) == {2: 34, 5: 33, 7: 33}
        assert split_equal(101, [7, 2, 5]) == {2: 34, 5: 34, 7: 33}

    def test_order_independent(self):
        assert split_equal(100, [7, 2, 5]) == split_equal(100, [5, 7, 2])

    def test_single_user(self):
        assert split_equal(12345, [42]) == {42: 12345}

    def test_amount_smaller_than_member_count_allows_zero_shares(self):
        result = split_equal(2, [3, 1, 2])
        assert result == {1: 1, 2: 1, 3: 0}
        assert sum(result.values()) == 2

    def test_rejects_duplicates(self):
        with pytest.raises(ValueError, match="duplicates"):
            split_equal(100, [1, 1, 2])

    def test_rejects_empty_users(self):
        with pytest.raises(ValueError, match="empty"):
            split_equal(100, [])

    @pytest.mark.parametrize("bad_amount", [0, -100, 100.0, True, "100"])
    def test_rejects_invalid_amount(self, bad_amount):
        with pytest.raises(ValueError):
            split_equal(bad_amount, [1, 2])

    @pytest.mark.parametrize("bad_uid", [0, -1, 1.5, True])
    def test_rejects_invalid_user_id(self, bad_uid):
        with pytest.raises(ValueError):
            split_equal(100, [1, bad_uid])


class TestSplitExact:
    def test_valid_exact_split_sorted_and_copied(self):
        raw = {5: 400, 2: 600}
        result = split_exact(1000, raw)
        assert result == {2: 600, 5: 400}
        assert list(result.keys()) == [2, 5]
        raw[2] = 0
        assert result[2] == 600

    def test_allows_zero_share(self):
        assert split_exact(500, {1: 500, 2: 0}) == {1: 500, 2: 0}

    @pytest.mark.parametrize("shares", [{1: 300, 2: 300}, {1: 700, 2: 400}])
    def test_rejects_sum_mismatch(self, shares):
        with pytest.raises(ValueError, match="expected 1000"):
            split_exact(1000, shares)

    def test_rejects_negative_share(self):
        with pytest.raises(ValueError, match=">= 0"):
            split_exact(1000, {1: 1100, 2: -100})

    def test_rejects_empty_shares(self):
        with pytest.raises(ValueError, match="empty"):
            split_exact(1000, {})

    @pytest.mark.parametrize("bad_share", [500.0, True, "500"])
    def test_rejects_non_int_share(self, bad_share):
        with pytest.raises(ValueError, match="integer"):
            split_exact(500, {1: bad_share})

    @pytest.mark.parametrize("bad_amount", [0, -500, 500.0, False])
    def test_rejects_invalid_amount(self, bad_amount):
        with pytest.raises(ValueError):
            split_exact(bad_amount, {1: 500})


class TestSplitPercentage:
    def test_clean_percentages(self):
        assert split_percentage(1000, {3: 2000, 1: 5000, 2: 3000}) == {
            1: 500,
            2: 300,
            3: 200,
        }

    def test_largest_remainder_wins_over_lower_user_id(self):
        # 1 paisa * 1000 bps = 1000 (rem 1000)
        # 1 paisa * 9000 bps = 9000 (rem 9000) -> user 2 must win the 1 paisa
        assert split_percentage(1, {1: 1000, 2: 9000}) == {1: 0, 2: 1}

    def test_equal_remainder_tie_breaks_by_lower_user_id(self):
        # 100 paise * 3333 bps = 333300 -> base 33, rem 3300
        # 100 paise * 3334 bps = 333400 -> base 33, rem 3400 -> user 3 wins 1 paisa
        assert split_percentage(100, {1: 3333, 2: 3333, 3: 3334}) == {
            1: 33,
            2: 33,
            3: 34,
        }
        # All equal remainders for 1 paisa split 50/50 -> lower user_id (2) wins
        assert split_percentage(1, {5: 5000, 2: 5000}) == {2: 1, 5: 0}

    def test_zero_bps_member_never_gets_remainder_paisa(self):
        result = split_percentage(1, {1: 0, 2: 5000, 3: 5000})
        assert result == {1: 0, 2: 1, 3: 0}

    def test_rejects_bps_not_summing_to_10000(self):
        with pytest.raises(ValueError, match=str(TOTAL_BPS)):
            split_percentage(1000, {1: 5000, 2: 4999})
        with pytest.raises(ValueError, match=str(TOTAL_BPS)):
            split_percentage(1000, {1: 5000, 2: 5001})

    def test_rejects_negative_bps(self):
        with pytest.raises(ValueError, match=">= 0"):
            split_percentage(1000, {1: 11000, 2: -1000})

    def test_rejects_empty_bps(self):
        with pytest.raises(ValueError, match="empty"):
            split_percentage(1000, {})

    @pytest.mark.parametrize("bad_bps", [5000.0, True, "5000"])
    def test_rejects_non_int_bps(self, bad_bps):
        with pytest.raises(ValueError, match="integer"):
            split_percentage(1000, {1: bad_bps, 2: 5000})

    @pytest.mark.parametrize("bad_amount", [0, -1, 100.5, True])
    def test_rejects_invalid_amount(self, bad_amount):
        with pytest.raises(ValueError):
            split_percentage(bad_amount, {1: 10000})

    def test_sum_invariant_across_amounts(self):
        bps = {10: 3333, 2: 1667, 7: 2500, 4: 2500}
        for amount in [1, 2, 3, 7, 99, 100, 101, 999, 10001]:
            result = split_percentage(amount, bps)
            assert sum(result.values()) == amount
            assert all(type(v) is int and v >= 0 for v in result.values())
