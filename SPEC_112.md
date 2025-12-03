MIT License
Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the “Software”)…

(以下 MIT ライセンス全文)


---

## 2️⃣ SPEC_112.md（正式仕様書）

`stage112/SPEC_112.md` を新規作成して、これを入れてください：

```markdown
# SPEC_112 – QSP-108 Chunked Large File Transfer Specification

## 1. Overview

Stage112 defines a **chunked, streaming** quantum-safe file transfer protocol  
for large binary files (10MB–1GB class).  
It extends Stage111 by splitting the file into fixed-size chunks and  
encrypting each chunk independently with QSP-108 (HKDF + AES-256-GCM).

---

## 2. Cryptographic Components

### 2.1 Base Key
- Length: 64–128 bytes
- Source: QKD (demo key used in Stage112)

### 2.2 Key Derivation (HKDF-SHA256)

```text
session_key = HKDF(key = qkd_key, info="QSP-108", length=32)

2.3 AEAD (AES-256-GCM)

Nonce: 12 bytes (unique per chunk)

Tag: 16 bytes

Provides authenticated encryption for each chunk

3. Associated Data (AAD) per chunk

Each encrypted chunk uses AAD with the following fields:

Field	Description
protocol	"QSP-108-v1"
role	"client" or "server"
purpose	"stage112_chunk"
filename	Original filename
mime_type	Detected MIME type (e.g. image/png)
chunk_id	0-based chunk index (0,1,2,...)
timestamp	Unix time

Tampering with any AAD field breaks the GCM tag
and causes decryption to fail.

4. Transport Protocol (TCP)
4.1 Connection

TCP connection from client to server (HOST = 127.0.0.1, PORT = 5022)

4.2 Framing (line-based)

The stream is structured as newline-separated JSON:

Header line (file info) – first line:

{
  "filename": "big_test.bin",
  "mime_type": "application/octet-stream",
  "file_size": 10485760,
  "chunk_size": 262144
}


Chunk lines – one line per encrypted chunk:

Each line is a compact JSON of QSP108Ciphertext:

{
  "nonce": "BASE64...",
  "ciphertext": "BASE64...",
  "tag": "BASE64...",
  "associated_data": {
    "protocol": "QSP-108-v1",
    "role": "client",
    "purpose": "stage112_chunk",
    "filename": "big_test.bin",
    "mime_type": "application/octet-stream",
    "chunk_id": 0,
    "timestamp": 1234567890
  }
}

5. Client Behavior

Open file in binary mode

Detect MIME type (fallback: application/octet-stream)

Compute file_size and select CHUNK_SIZE

Send header line (file info JSON + \n)

For chunk_id = 0,1,2,...:

Read CHUNK_SIZE bytes

Encrypt with QSP-108 using AAD including chunk_id

Convert to one-line JSON

Send <json>\n over TCP

6. Server Behavior

Accept TCP connection

Wrap socket with makefile("r") for line-based reading

Read first line → parse header JSON

Open output file at received_files/<filename>

For each subsequent line:

Parse JSON into QSP108Ciphertext

Verify GCM tag and decrypt using QKD-derived key

Append plaintext bytes to the output file

Track received chunk_id for logging/debug

After EOF, the reconstructed file is a bit-exact copy of the original.

7. Security Considerations

AES-256-GCM provides confidentiality + integrity per chunk

AAD binds filename, MIME type, and chunk_id to each ciphertext

Line-based framing avoids partial/ambiguous JSON parsing

Designed for future replacement of the demo key with a real QKD key

Replay and reordering detection can be added using chunk_id + timestamp

8. Future Work

Multi-connection parallel transfer (for faster throughput)

Resume/retry mechanism using last received chunk_id

Hybrid key exchange (X25519 + QKD)

Digital signatures (e.g. SPHINCS+) for sender authentication

9. Version

SPEC_112 – v1.0
Author: Motohiro Suzuki
2025