# iperf3_bg

A Python utility for managing iperf3 server and client processes as background tasks with automatic logging and graceful shutdown handling.

## Summary

This project provides a simple framework for running long-running processes (specifically iperf3 server and client) in the background with:

- **Separate logging**: stdout and stderr are captured to separate log files
- **Process isolation**: Processes run in detached sessions, independent of the parent process
- **Health monitoring**: Continuous checks to detect if processes stop unexpectedly
- **Graceful shutdown**: Handles Ctrl+C with proper cleanup (terminate → kill fallback)

### Components

- **`BgProcess`** (`src/bgproc.py`): A reusable class for managing background subprocesses with logging
- **`main.py`** (`src/main.py`): Example implementation running iperf3 server and client for 1 hour

## Architecture

### Process Flow

```mermaid
flowchart TB
    Start([Start main.py]) --> CreateServer[Create iperf3 Server<br/>BgProcess on port 5201]
    CreateServer --> StartServer[Start Server Process]
    StartServer --> CreateClient[Create iperf3 Client<br/>BgProcess to 127.0.0.1:5201]
    CreateClient --> StartClient[Start Client Process]
    StartClient --> Monitor{Monitor Loop}
    
    Monitor -->|Every 10s| CheckServer{Server<br/>Running?}
    CheckServer -->|No| StopUnexpected[Print Error & Exit]
    CheckServer -->|Yes| CheckClient{Client<br/>Running?}
    CheckClient -->|No| StopUnexpected
    CheckClient -->|Yes| Wait[Sleep 10s]
    Wait --> Monitor
    
    Monitor -->|Ctrl+C| StopClient[Stop Client<br/>terminate → kill if needed]
    StopClient --> StopServer[Stop Server<br/>terminate → kill if needed]
    StopServer --> CloseFiles[Close Log Files]
    CloseFiles --> End([Done])
    StopUnexpected --> End
```

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant Server as BgProcess(Server)
    participant Client as BgProcess(Client)
    participant iperf3_srv as iperf3 server
    participant iperf3_cli as iperf3 client

    User->>Main: Run main.py
    Main->>Server: make_iperf_server(5201)
    Main->>Server: start()
    Server->>iperf3_srv: Popen(['iperf3', '-s', '-p', '5201'])
    Note over Server,iperf3_srv: stdout → iperf_server_5201.log<br/>stderr → iperf_server_5201.err
    
    Main->>Client: make_iperf_client('127.0.0.1', 5201)
    Main->>Client: start()
    Client->>iperf3_cli: Popen(['iperf3', '-c', '127.0.0.1', '-t', '3600', '-p', '5201'])
    Note over Client,iperf3_cli: stdout → iperf_client_127.0.0.1_5201.log<br/>stderr → iperf_client_127.0.0.1_5201.err
    
    loop Every 10 seconds
        Main->>Server: is_running()?
        Main->>Client: is_running()?
        alt Process stopped unexpectedly
            Main->>Main: Break loop
        end
    end
    
    User->>Main: Ctrl+C (KeyboardInterrupt)
    Main->>Client: stop()
    Client->>iperf3_cli: terminate() / kill()
    Main->>Server: stop()
    Server->>iperf3_srv: terminate() / kill()
    Main->>User: Done.
```

## Usage

```bash
python src/main.py
```

The script will:
1. Start an iperf3 server on port 5201
2. Start an iperf3 client connecting to 127.0.0.1:5201 for 1 hour
3. Monitor both processes every 10 seconds
4. Wait for Ctrl+C to gracefully stop both processes

## Log Files

- `iperf_server_5201.log` - Server stdout
- `iperf_server_5201.err` - Server stderr
- `iperf_client_127.0.0.1_5201.log` - Client stdout
- `iperf_client_127.0.0.1_5201.err` - Client stderr

## Requirements

- Python 3.x
- iperf3 installed and available in PATH
