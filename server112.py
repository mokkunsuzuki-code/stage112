# server112.py
import socket
import json
from pathlib import Path
from qsp_108_protocol import qsp108_decrypt, QSP108Ciphertext

HOST = "127.0.0.1"
PORT = 5022

DEMO_QKD_KEY = b"QSP-108-DEMO-KEY-" * 4


def run_server():
    print("[SERVER] Stage112 file server started")
    recv_dir = Path("received_files")
    recv_dir.mkdir(exist_ok=True)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(1)
        print(f"[SERVER] Listening on {HOST}:{PORT} ...")

        conn, addr = s.accept()
        with conn:
            print(f"[SERVER] Client connected: {addr}")

            # 行単位で読み取るためのラッパ
            reader = conn.makefile("r", encoding="utf-8")

            # ① 最初の1行はファイル情報ヘッダー
            header_line = reader.readline()
            if not header_line:
                print("[SERVER] No header received. Abort.")
                return

            file_info = json.loads(header_line)
            filename = file_info["filename"]
            mime_type = file_info["mime_type"]
            file_size = file_info["file_size"]
            chunk_size = file_info["chunk_size"]

            out_path = recv_dir / filename
            print(f"[SERVER] Receiving file: {filename} ({file_size} bytes, mime={mime_type})")
            print(f"[SERVER] Chunk size: {chunk_size} bytes")

            # ② 以降の各行がチャンク暗号データ
            with open(out_path, "wb") as out_f:
                chunk_count = 0
                for line in reader:
                    line = line.strip()
                    if not line:
                        continue

                    cipher_obj = QSP108Ciphertext.from_json(line)
                    plaintext = qsp108_decrypt(DEMO_QKD_KEY, cipher_obj)

                    out_f.write(plaintext)

                    cid = cipher_obj.associated_data.get("chunk_id", -1)
                    print(f"[SERVER] Received & decrypted chunk {cid}")
                    chunk_count += 1

            print(f"[SERVER] File saved: {out_path} (chunks={chunk_count})")


if __name__ == "__main__":
    run_server()
