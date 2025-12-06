
from asyncio import sleep
from bgproc import BgProcess

def make_iperf_server(port: int = 5201) -> BgProcess:
    cmd = ["iperf3", "-s", "-p", str(port)]
    return BgProcess(cmd, log_file=f"iperf_server_{port}.log", err_file=f"iperf_server_{port}.err")

# run for 1 hour
def make_iperf_client(ipaddr: str, port: int = 5201) -> BgProcess:
    cmd = ["iperf3", "-c", ipaddr, "-t", "3600", "-p", str(port)]
    return BgProcess(cmd, log_file=f"iperf_client_{ipaddr}_{port}.log", err_file=f"iperf_client_{ipaddr}_{port}.err")


if __name__ == "__main__":
    server = make_iperf_server(port=5201)
    server.start()
    client = make_iperf_client(ipaddr="127.0.0.1", port=5201)
    client.start()

    # get user input to stop
    try:
        while True:
            print("iperf3 server and client are running. Press Ctrl+C to stop.")
            if not server.is_running():
                print("iperf3 server has stopped unexpectedly: ", server.proc.poll())
                break
            if not client.is_running():
                print("iperf3 client has stopped unexpectedly: ", client.proc.poll())
                break
            sleep(10)
    except KeyboardInterrupt:

        client.stop()
        rc = client.proc.poll()   # non-None now
        print("Client stopped with:", rc)

        server.stop()
        rc = server.proc.poll()   # non-None now
        print("Server stopped with:", rc)

        print("Done.")

