`stage111/SPEC_111.md` を新規作成して、以下を貼ってください👇

---

```markdown
# SPEC_111 – QSP-108 Binary File Transfer Specification

## 1. Overview
Stage111 defines a quantum-safe transfer protocol for arbitrary binary files  
(images, PDFs, text, executable blobs).  
It enhances Stage110 with MIME type detection and AAD integrity binding.

---

## 2. Cryptographic Components

### 2.1 Base Key
- Length: 64–128 bytes  
- Source: QKD (demo key for Stage111)

### 2.2 Key Derivation (HKDF)
session_key = HKDF(key = qkd_key, info="QSP-108", length=32)

yaml
コードをコピーする

### 2.3 AEAD (AES-256-GCM)
- Nonce: 12 bytes  
- Tag: 16 bytes  
- Provides confidentiality + integrity  

---

## 3. Associated Data (AAD)

| Field        | Description |
|--------------|-------------|
| protocol     | "QSP-108-v1" |
| role         | "client" or "server" |
| purpose      | "stage111_file_transfer" |
| filename     | Original filename |
| mime_type    | Detected MIME type |
| timestamp    | Unix time |

**Tampering with any of these fields invalidates the GCM tag.**

---

## 4. JSON Ciphertext Format

```json
{
  "nonce": "BASE64...",
  "ciphertext": "BASE64...",
  "tag": "BASE64...",
  "associated_data": {
    "protocol": "QSP-108-v1",
    "role": "client",
    "purpose": "stage111_file_transfer",
    "filename": "test_image.png",
    "mime_type": "image/png",
    "timestamp": 1234567890
  }
}
5. Transport Layer (TCP)
Client Steps
Read file as binary

Detect MIME type

Encrypt using QSP-108

Serialize to JSON

Send over TCP

Server Steps
Receive JSON

Deserialize to QSP108Ciphertext

Verify GCM tag

Decrypt

Save as:

php-template
コードをコピーする
received_files/<filename>
6. Security Notes
AES-GCM prevents tampering and spoofing

MIME + filename are protected via AAD

Replay protection via timestamp

Protocol is QKD-ready (drop-in key replacement)

7. Future Extensions
Large file streaming (Stage112)

Full integration with QKD → Stage113

X25519 + QKD hybrid key exchange

SPHINCS+ signatures for sender authentication

8. Version
SPEC_111 – v1.0
Author: Motohiro Suzuki
2025