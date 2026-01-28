from socket import *
import sys, os

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5005
CHUNK_SIZE = 1024

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 udp_client.py <file_to_send>")
        sys.exit(1)

    path = sys.argv[1]
    if not os.path.isfile(path):
        print("File does not exist:", path)
        sys.exit(1)

    fname = os.path.basename(path)
    fsize = os.path.getsize(path)

    s = socket(AF_INET, SOCK_DGRAM)

    meta = f"META:{fsize}:{fname}".encode()
    s.sendto(meta, (SERVER_IP, SERVER_PORT))
    print(f"Sent metadata for '{fname}', size {fsize} bytes")

    with open(path, "rb") as f:
        sent = 0
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            s.sendto(chunk, (SERVER_IP, SERVER_PORT))
            sent += len(chunk)
            print(f"Sent {sent}/{fsize} bytes")

    s.close()
    print("File transmission complete.")

if __name__ == "__main__":
    main()

