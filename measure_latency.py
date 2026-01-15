import time
import statistics
from rpc_runtime import RPCClient

def add_local(a, b):
    return int(a) + int(b)

def measure_local(n=10000):
    # warmup
    for _ in range(100):
        add_local(1, 2)
    times = []
    for _ in range(n):
        t0 = time.perf_counter()
        add_local(1, 2)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000.0)  
    return times

def measure_rpc(n=1000, persistent=True):
    client = RPCClient(host='127.0.0.1', port=5000, persistent=persistent)
    try:
        for _ in range(100):
            client.call("add", [1, 2])
        times = []
        for _ in range(n):
            t0 = time.perf_counter()
            client.call("add", [1, 2])
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000.0)
        return times
    finally:
        client.close()

def summarize(times):
    return {
        "count": len(times),
        "mean_ms": statistics.mean(times),
        "median_ms": statistics.median(times),
        "stdev_ms": statistics.stdev(times) if len(times) > 1 else 0.0
    }

if __name__ == "__main__":
    local_times = measure_local(n=10000)
    rpc_times = measure_rpc(n=2000, persistent=True)

    local_stats = summarize(local_times)
    rpc_stats = summarize(rpc_times)

    print("Local add() stats:", local_stats)
    print("RPC add() stats:", rpc_stats)

    with open("results.md", "w") as f:
        f.write("# RPC Latency Results\n\n")
        f.write("| Test | Iterations | Mean (ms) | Median (ms) | Stddev (ms) |\n")
        f.write("|---|---:|---:|---:|---:|\n")
        f.write(f"| Local function call | {local_stats['count']} | {local_stats['mean_ms']:.6f} | {local_stats['median_ms']:.6f} | {local_stats['stdev_ms']:.6f} |\n")
        f.write(f"| RPC call (persistent conn) | {rpc_stats['count']} | {rpc_stats['mean_ms']:.6f} | {rpc_stats['median_ms']:.6f} | {rpc_stats['stdev_ms']:.6f} |\n")
    print("Wrote results.md")