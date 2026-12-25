from collections.abc import Sequence

TOTAL_BPS = 10_000  # 100.00% represented in integer basis points (1% = 100 bps)


def _require_int(value: object, name: str) -> int:
    # In Python, bool is a subclass of int (isinstance(True, int) is True).
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    return value


def _validate_amount_paise(amount_paise: int) -> int:
    amount = _require_int(amount_paise, "amount_paise")
    if amount <= 0:
        raise ValueError("amount_paise must be greater than 0")
    return amount


def _validate_user_id(user_id: int) -> int:
    uid = _require_int(user_id, "user_id")
    if uid <= 0:
        raise ValueError("user_id must be greater than 0")
    return uid


def split_equal(amount_paise: int, user_ids: Sequence[int]) -> dict[int, int]:
    """Split amount_paise equally, giving +1 paisa remainders to lowest user_ids."""
    amount = _validate_amount_paise(amount_paise)
    if not user_ids:
        raise ValueError("user_ids must not be empty")

    validated_ids = [_validate_user_id(uid) for uid in user_ids]
    if len(set(validated_ids)) != len(validated_ids):
        raise ValueError("user_ids must not contain duplicates")

    ordered_ids = sorted(validated_ids)
    base, remainder = divmod(amount, len(ordered_ids))
    return {
        uid: base + (1 if idx < remainder else 0)
        for idx, uid in enumerate(ordered_ids)
    }


def split_exact(amount_paise: int, shares_paise: dict[int, int]) -> dict[int, int]:
    """Validate and return exact integer-paise shares sorted by user_id."""
    amount = _validate_amount_paise(amount_paise)
    if not shares_paise:
        raise ValueError("shares_paise must not be empty")

    cleaned: dict[int, int] = {}
    for uid, share in shares_paise.items():
        clean_uid = _validate_user_id(uid)
        clean_share = _require_int(share, f"share for user {clean_uid}")
        if clean_share < 0:
            raise ValueError(f"share for user {clean_uid} must be >= 0")
        cleaned[clean_uid] = clean_share

    total = sum(cleaned.values())
    if total != amount:
        raise ValueError(
            f"exact shares sum to {total} paise, expected {amount} paise"
        )

    return {uid: cleaned[uid] for uid in sorted(cleaned)}


def split_percentage(amount_paise: int, shares_bps: dict[int, int]) -> dict[int, int]:
    """Split amount_paise by basis points (sum == 10000) using largest remainders."""
    amount = _validate_amount_paise(amount_paise)
    if not shares_bps:
        raise ValueError("shares_bps must not be empty")

    cleaned_bps: dict[int, int] = {}
    for uid, bps in shares_bps.items():
        clean_uid = _validate_user_id(uid)
        clean_bps = _require_int(bps, f"bps for user {clean_uid}")
        if clean_bps < 0:
            raise ValueError(f"bps for user {clean_uid} must be >= 0")
        cleaned_bps[clean_uid] = clean_bps

    total_bps = sum(cleaned_bps.values())
    if total_bps != TOTAL_BPS:
        raise ValueError(
            f"percentage shares sum to {total_bps} bps, expected {TOTAL_BPS} bps"
        )

    result: dict[int, int] = {}
    remainders: dict[int, int] = {}
    for uid, bps in cleaned_bps.items():
        base, rem = divmod(amount * bps, TOTAL_BPS)
        result[uid] = base
        remainders[uid] = rem

    leftover = amount - sum(result.values())
    # Largest remainder gets +1 paisa; ties break by smaller user_id.
    priority = sorted(cleaned_bps.keys(), key=lambda uid: (-remainders[uid], uid))
    for uid in priority[:leftover]:
        result[uid] += 1

    return {uid: result[uid] for uid in sorted(result)}
