 ChatterBox: Real-Time Multi-Client Communication System 💬

A high-performance, multithreaded client-server communication application built in Python using low-level TCP sockets and an event-driven desktop GUI powered by Kivy.


 🚀 Overview
ChatterBox is designed to demonstrate robust network programming, concurrent client handling, and asynchronous UI integration. It allows multiple clients to connect to a centralized socket server simultaneously for group broadcasting and private messaging with minimal latency.

 🛠️ Key Features
- Multithreaded TCP Server:** Handles multiple concurrent client connections asynchronously without thread starvation or race conditions.
- Group & Private Messaging:** Broadcasts messages in public chat channels while supporting one-on-one direct communication sessions.
- Active Session Registry:** Automatically tracks connected users, detects abrupt connection drops, and resolves duplicate usernames.
- Event-Driven Kivy GUI:** Responsive desktop user interface with real-time asynchronous message feeds, status indicators, and notification popups.
- Fault-Tolerant Networking:** Implements structured packet framing, socket timeouts, and graceful disconnection protocols.


💻 Tech Stack
-Language: Python 3.8+
- Networking: TCP/IP Sockets (`socket`), Multithreading (`threading`)
- GUI Framework:Kivy
- Data Serialization:JSON / String Encoding



 
