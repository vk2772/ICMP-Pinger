from socket import *
import os
import sys
import struct
import time
import select
import binascii

ICMP_ECHO_REQUEST = 8

def checksum(string):
    csum = 0
    countTo = (len(string) // 2) * 2
    count = 0

    while count < countTo:
        thisVal = string[count+1] * 256 + string[count]
        csum = csum + thisVal
        csum = csum & 0xffffffff
        count = count + 2

    if countTo < len(string):
        csum = csum + string[len(string) - 1]
        csum = csum & 0xffffffff

    csum = (csum >> 16) + (csum & 0xffff)
    csum = csum + (csum >> 16)
    answer = ~csum
    answer = answer & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    return answer

def receiveOnePing(mySocket, ID, timeout, destAddr):
    timeLeft = timeout

    while True:
        startedSelect = time.time()
        ready = select.select([mySocket], [], [], timeLeft)
        howLongInSelect = time.time() - startedSelect

        if ready[0] == []:      # Timeout
            return "Request timed out."

        timeReceived = time.time()
        recPacket, addr = mySocket.recvfrom(1024)

        # IP header (20 bytes)
        ipHeader = recPacket[:20]
        iph = struct.unpack("!BBHHHBBH4s4s", ipHeader)
        ttl = iph[5]

        # ICMP header (next 8 bytes)
        icmpHeader = recPacket[20:28]
        icmpType, code, checksum_rcv, packetID, sequence = \
            struct.unpack("bbHHh", icmpHeader)

        # Only care about Echo Reply for our ID
        if icmpType == 0 and packetID == ID:
            data = recPacket[28:]
            timeSent = struct.unpack("d", data[:8])[0]
            rtt = (timeReceived - timeSent) * 1000.0
            return f"Reply from {destAddr}: RTT = {rtt:.3f} ms, TTL = {ttl}"

        timeLeft -= howLongInSelect
        if timeLeft <= 0:
            return "Request timed out."


def sendOnePing(mySocket, destAddr, ID):
    # Header is type (8), code (8), checksum (16), id (16), sequence (16)
    myChecksum = 0

    # Make a dummy header with a 0 checksum
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    data = struct.pack("d", time.time())

    # Calculate checksum on the data and the dummy header.
    myChecksum = checksum(header + data)

    # Convert 16-bit integers from host to network  byte order
    if sys.platform == 'darwin':
        myChecksum = htons(myChecksum) & 0xffff
    else:
        myChecksum = htons(myChecksum)

    # Now that we have the right checksum, put it in the header
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    packet = header + data

    # Send the packet
    mySocket.sendto(packet, (destAddr, 1))

def doOnePing(destAddr, timeout):
    icmp = getprotobyname("icmp")
    mySocket = socket(AF_INET, SOCK_RAW, icmp)

    myID = os.getpid() & 0xFFFF
    sendOnePing(mySocket, destAddr, myID)
    delay = receiveOnePing(mySocket, myID, timeout, destAddr)

    mySocket.close()
    return delay
    
def ping(host, timeout=1, count=10):
    dest = gethostbyname(host)
    print("Pinging " + dest + " using Python:\n")

    sent = 0
    received = 0
    rtts = []

    for i in range(count):
        sent += 1
        reply = doOnePing(dest, timeout)
        print(reply)

        if reply.startswith("Reply from"):
            # extract RTT number from the string
            try:
                rtt_str = reply.split("RTT = ")[1].split(" ms")[0]
                rtt = float(rtt_str)
                rtts.append(rtt)
                received += 1
            except:
                pass

        time.sleep(1)

    print("\n--- Ping statistics ---")
    print(f"{sent} packets transmitted, {received} received, "
          f"{(sent-received)/sent*100:.1f}% packet loss")
    if rtts:
        print(f"rtt min/avg/max = {min(rtts):.3f}/{sum(rtts)/len(rtts):.3f}/{max(rtts):.3f} ms")


if __name__ == "__main__":
    ping("www.sydney.edu.au", count=10)















