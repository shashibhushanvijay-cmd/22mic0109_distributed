from rpc_runtime import RPCClient

if __name__ == "__main__":
    # Example usage
    client = RPCClient(host='127.0.0.1', port=5000, persistent=True)
    
    try:
        result = client.call("add", [5, 3])
        print(f"add(5, 3) = {result}")
        
        result = client.call("multiply", [4, 7])
        print(f"multiply(4, 7) = {result}")
        
    finally:
        client.close()
