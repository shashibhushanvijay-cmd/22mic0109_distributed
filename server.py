from rpc_runtime import RPCServer

def add(a, b):
    return int(a) + int(b)

def multiply(a, b):
    return int(a) * int(b)

if __name__ == "__main__":
    server = RPCServer(host='127.0.0.1', port=5000)
    server.register(add)
    server.register(multiply)
    
    print("RPC Server listening on 127.0.0.1:5000")
    print("Registered methods: add, multiply")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.shutdown()
