# README

This zip file contains:

- icmp_pinger.py: a Python ICMP ping client that sends Echo Requests, receives Echo Replies, measures RTT, and prints min/avg/max RTT and packet loss after a fixed number of pings.
- udp_server.py: a UDP server that listens on a UDP port, receives a file sent in multiple UDP packets (using a simple META header) and reconstructs it as 'recv_<filename>'.
- udp_client.py: a UDP client that reads a local file and sends it to the server in fixed-size chunks, supporting files that span multiple packets.
- Wireshark screenshots (inside the report):
  - ICMP capture showing ICMP Echo packets and their data payload (from "icmp_pinger.py").
  - UDP capture showing multiple UDP packets carrying parts of a transmitted file.
- Wireshark capture of icmp pings
- A report of the submission

These files and screenshots together demonstrate basic ICMP ping behavior, summary RTT statistics, and how protocol payloads (UDP and potentially ICMP) can be used to transfer or exfiltrate file data.

