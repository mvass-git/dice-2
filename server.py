import asyncio
import json
import random

import sqlite3

conn = sqlite3.connect("test.db")
cursor = conn.cursor()

HOST, PORT = "0.0.0.0", 646

clients = []

async def broadcast(msg):
    data = json.dumps({"message":msg}).encode()

    for name, writer in clients:
        try:
            writer.write(data)
            print(f"[SERVER] message {msg} sent to {name}")
            await writer.drain()
        except:
            pass


async def client_handler(reader, writer):
    # data = await reader.read(1024) # {"name":"____"}
    # dict_data = json.loads(data.decode().strip())
    

    try:
        while True:
            data = await reader.read(1024)

            if not data:
                break
            msg = json.loads(data.decode().strip()) # {"command":"------"}
            print(f"[SERVER] received {msg}")
            if msg.get("name"):
                name = msg.get("name")
                clients.append((name, writer))
                print(f"[SERVER] {name} connected")
                await broadcast(f"{name} connected")
            if msg.get("command") == "roll":
                respond = f"{name} - " +str(random.randint(1, 6))
                await broadcast(respond)
            if msg.get("command") == "login":
                #{"command":"login", "username":"ahmed", "password":"allah"}
                username = msg.get("username")
                password = msg.get("password")

                cursor.execute("""
                SELECT * FROM login_data
                WHERE name = ? AND password = ?
                """, (username, password))
                rows = cursor.fetchall()

                if len(rows) == 1:
                    msg = json.dumps({"login_status":"success"}).encode()
                else:
                    msg = json.dumps({"login_status":"failed"}).encode()
                
                try:
                    writer.write(msg)
                    await writer.drain()
                except:
                    pass
            if msg.get("command") == "signup":
                username = msg.get("username")
                password = msg.get("password")

                cursor.execute(
                    """
                    SELECT name FROM login_data WHERE name = ?
                    """,
                    (username,)
                )

                rows = cursor.fetchall()

                if not rows:
                    cursor.execute(
                        """
                        INSERT INTO login_data (name, password) VALUES (?, ?)
                        """,
                        (username, password)
                    )
                    conn.commit()
                    msg = json.dumps({"login_status":"success"}).encode()
                else:
                    msg = json.dumps({"error":"user already exists"}).encode()
                
                try:
                    writer.write(msg)
                    await writer.drain()
                except:
                    pass





    except Exception as e:
        print(f"client handler error: {e}")

    

async def main():
    server = await asyncio.start_server(client_handler, HOST, PORT)
    print("[SERVER] start server")
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())