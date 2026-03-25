# Titan Vault Pro v2.0

A local, encrypted password manager built with Python and CustomTkinter.

## Features

- AES encryption via Fernet (cryptography library)
- Master password with PBKDF2-HMAC-SHA256 key derivation (480,000 iterations)
- Auto security wipe after 5 failed login attempts
- One-click copy to clipboard
- Local SQLite storage — no cloud, no network

## Requirements

```
customtkinter
cryptography
pyperclip
Pillow
```

Install dependencies:

```bash
pip install customtkinter cryptography pyperclip Pillow
```

## Usage

```bash
python main.py
```

1. Enter your master password to unlock the vault
2. On first run, a new `salt.bin` and `vault.db` are created automatically
3. Add a service name and password, then click **Store Encrypted**
4. Click **Copy** to copy any stored password to clipboard

## Security Notes

- `salt.bin` and `vault.db` are stored locally in the project directory
- **Do not lose your master password** — there is no recovery mechanism
- After 5 incorrect login attempts, all data is permanently wiped
- Keep `salt.bin` backed up securely; losing it makes existing entries unrecoverable

## Files

| File | Description |
|------|-------------|
| `main.py` | Application entry point |
| `vault.db` | Encrypted password database (auto-generated) |
| `salt.bin` | Key derivation salt (auto-generated) |
| `logo.png` | Optional app logo |
