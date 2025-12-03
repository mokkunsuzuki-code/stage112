# Stage112 – Quantum-Safe Large File Transfer (Streaming + Chunked)

Stage112 extends the QSP-108 quantum-safe encryption protocol  
(HKDF-SHA256 + AES-256-GCM + AAD) to support **large files**  
(e.g. 10MB, 100MB, 1GB) via **chunked streaming** over TCP.

Instead of encrypting the whole file at once, Stage112:

- Splits the file into fixed-size chunks (e.g. 256KB)
- Encrypts each chunk with AES-256-GCM
- Attaches `chunk_id` and metadata in AAD
- Sends each encrypted chunk as a single JSON line over TCP
- Reconstructs the file on the server side after authenticated decryption

This is equivalent to the core engine of a secure cloud storage transfer  
(Dropbox / Google Drive / Box) but with a **quantum-safe crypto core**.

---

## 🔐 Features

- QSP-108 (HKDF-SHA256 + AES-256-GCM) for each chunk
- Chunked streaming transfer (no need to load the whole file into RAM)
- AAD includes filename, MIME type, chunk_id, protocol info
- Suitable for large files (10MB–1GB class)
- TCP-based transport with simple line-based framing
- QKD-ready: just replace the demo key with a real QKD key source

---

## 📁 Folder Structure

```text
stage112/
 ├── qsp_108_protocol.py      # Stage108 cryptographic core
 ├── client112.py             # Chunked sender (large file client)
 ├── server112.py             # Chunked receiver (large file server)
 ├── sample_message.txt       # Small test file
 ├── big_test.bin             # Example large test file (10MB)
 ├── received_files/          # Decrypted outputs
 ├── README.md
 └── SPEC_112.md              # Technical specification
▶ How to Run (Small file demo)
1. Prepare a sample file
Place a file in stage112/, for example:

text
コードをコピーする
sample_message.txt
Make sure client112.py has:

python
コードをコピーする
FILE_TO_SEND = "sample_message.txt"
2. Start the server (Terminal #1)
bash
コードをコピーする
cd stage112
python3 server112.py
3. Start the client (Terminal #2)
bash
コードをコピーする
cd stage112
python3 client112.py
If it succeeds, the server will show logs like:

text
コードをコピーする
Receiving file: sample_message.txt ...
Received & decrypted chunk 0
File saved: received_files/sample_message.txt (chunks=1)
▶ Large file demo (10MB random file)
1. Create a 10MB random file
bash
コードをコピーする
cd stage112
dd if=/dev/urandom of=big_test.bin bs=1m count=10
2. Set the file name in client112.py
python
コードをコピーする
FILE_TO_SEND = "big_test.bin"
3. Run again
Server:

bash
コードをコピーする
python3 server112.py
Client:

bash
コードをコピーする
python3 client112.py
You should see logs like:

text
コードをコピーする
[CLIENT] Sending: big_test.bin (10485760 bytes, mime=application/octet-stream)
[CLIENT] Sent chunk 0 ...
...

[SERVER] Receiving file: big_test.bin (10485760 bytes, mime=application/octet-stream)
[SERVER] Received & decrypted chunk 0
[SERVER] Received & decrypted chunk 1
...
[SERVER] File saved: received_files/big_test.bin (chunks=40)
🧠 Technical Summary
AES-256-GCM (AEAD) per chunk → confidentiality + integrity

HKDF-SHA256 derives session key from a QKD-compatible base key

AAD binds metadata (filename, MIME type, chunk_id, purpose)

Line-based JSON framing over TCP (makefile().readline())

Memory usage stays low even for large files

This is a production-style secure large file transfer engine
ready to be combined with real QKD hardware.

ライセンス（MIT License）
MIT License
Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the “Software”)…

(以下 MIT ライセンス全文)