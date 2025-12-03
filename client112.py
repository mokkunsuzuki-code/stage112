# client112.py
import socket
import mimetypes
from pathlib import Path
from qsp_108_protocol import qsp108_encrypt
import json

HOST = "127.0.0.1"
PORT = 5022

# 1チャンクのサイズ（バイト）
CHUNK_SIZE = 256 * 1024  # 256KB

# サーバーと共有していると仮定する QKD 由来の鍵（デモ用）
DEMO_QKD_KEY = b"QSP-108-DEMO-KEY-" * 4

# 🔥 送りたいファイル名（10MBランダムファイルを想定）
FILE_TO_SEND = "big_test.bin"


def run_client():
    print("[CLIENT] Stage112 started")
    file_path = Path(FILE_TO_SEND)

    if not file_path.exists():
        raise FileNotFoundError(f"{file_path} がありません。stage112 フォルダに置いてください。")

    # MIMEタイプ推定
    mime_type, _ = mimetypes.guess_type(str(file_path))
    if mime_type is None:
        mime_type = "application/octet-stream"

    file_size = file_path.stat().st_size
    print(f"[CLIENT] Sending: {file_path.name} ({file_size} bytes, mime={mime_type})")

    file_info = {
        "filename": file_path.name,
        "mime_type": mime_type,
        "file_size": file_size,
        "chunk_size": CHUNK_SIZE,
    }

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        # ① ファイル情報を最初に1行JSONで送る
        header_line = json.dumps(file_info, separators=(",", ":")) + "\n"
        s.sendall(header_line.encode("utf-8"))
        print("[CLIENT] Sent file info header")

        # ② ファイル本体をチャンクに分けて送信
        with open(file_path, "rb") as f:
            chunk_id = 0
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break

                cipher_obj = qsp108_encrypt(
                    DEMO_QKD_KEY,
                    chunk,
                    role="client",
                    purpose="stage112_chunk",
                    extra_context={
                        "filename": file_path.name,
                        "chunk_id": chunk_id,
                        "mime_type": mime_type,
                    },
                )

                # to_json() が複数行にならないよう、1行JSONに変換
                raw_json = cipher_obj.to_json()
                json_obj = json.loads(raw_json)
                compact_json = json.dumps(json_obj, separators=(",", ":"))

                line = compact_json + "\n"
                s.sendall(line.encode("utf-8"))

                print(f"[CLIENT] Sent chunk {chunk_id} ({len(chunk)} bytes)")
                chunk_id += 1

        print("[CLIENT] Done.")


if __name__ == "__main__":
    run_client()
