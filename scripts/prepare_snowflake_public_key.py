from pathlib import Path

def prepare_public_key():
    public_key_path = Path("keys/snowflake_rsa_key.pub")

    with open(public_key_path, "r", encoding="utf-8") as f:
        content = f.read()

    cleaned = (
        content.replace("-----BEGIN PUBLIC KEY-----", "")
        .replace("-----END PUBLIC KEY-----", "")
        .replace("\n", "")
        .strip()
    )

    print("Copy this value into Snowflake as RSA_PUBLIC_KEY:")
    print()
    print(cleaned)

if __name__ == "__main__":
    prepare_public_key()