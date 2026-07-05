from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_keys():
    keys_dir = Path("keys")
    keys_dir.mkdir(exist_ok=True)

    private_key_path = keys_dir / "snowflake_rsa_key.p8"
    public_key_path = keys_dir / "snowflake_rsa_key.pub"

    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    # Save private key in PKCS8 PEM format (Snowflake-compatible)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    with open(private_key_path, "wb") as f:
        f.write(private_pem)

    # Save public key in PEM format
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(public_key_path, "wb") as f:
        f.write(public_pem)

    print("Snowflake RSA keys generated successfully.")
    print(f"Private key: {private_key_path}")
    print(f"Public key: {public_key_path}")

if __name__ == "__main__":
    generate_keys()