def fix_base64_padding(b64_string: str) -> str:
    return b64_string + "=" * ((4 - len(b64_string) % 4) % 4)
