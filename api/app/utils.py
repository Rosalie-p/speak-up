import secrets

# no 0/O/1/I so a code read aloud or copied by hand is hard to get wrong
_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_tracking_code() -> str:
    return "SU-" + "".join(secrets.choice(_ALPHABET) for _ in range(8))
