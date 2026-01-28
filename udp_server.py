from socket import *

SERVER_IP = ""       # bind all interfaces
SERVER_PORT = 5005
BUFFER_SIZE = 4096

def main():
    s = socket(AF_INET, SOCK_DGRAM)
    s.bind((SERVER_IP, SERVER_PORT))
    print(f"UDP server listening on port {SERVER_PORT}")

    expected_size = None
    received_bytes = 0
    file_data = bytearray()
    filename = "received.bin"

    while True:
        data, addr = s.recvfrom(BUFFER_SIZE)

        if data.startswith(b"META:"):
            meta = data.decode().strip().split(":")
            if len(meta) == 3:
                _, size_str, fname = meta
                expected_size = int(size_str)
                filename = "recv_" + fname
                file_data = bytearray()
                received_bytes = 0
                print(f"Receiving '{filename}' of size {expected_size} bytes from {addr}")
            continue

        file_data.extend(data)
        received_bytes += len(data)
        print(f"Received {received_bytes}/{expected_size} bytes")

        if expected_size is not None and received_bytes >= expected_size:
            with open(filename, "wb") as f:
                f.write(file_data)
            print(f"File '{filename}' saved ({received_bytes} bytes). Ready for next file.")
            expected_size = None
            received_bytes = 0
            file_data = bytearray()

if __name__ == "__main__":
    main()

