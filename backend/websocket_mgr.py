from fastapi import WebSocket
from typing import List, Dict

class ConnectionManager:
    def __init__(self):
        # Store active connections grouped by client role ("police" or "tourist")
        self.active_connections: Dict[str, List[WebSocket]] = {
            "police": [],
            "tourist": []
        }

    async def connect(self, websocket: WebSocket, role: str):
        await websocket.accept()
        if role not in self.active_connections:
            self.active_connections[role] = []
        self.active_connections[role].append(websocket)

    def disconnect(self, websocket: WebSocket, role: str):
        if role in self.active_connections and websocket in self.active_connections[role]:
            self.active_connections[role].remove(websocket)

    async def broadcast_to_role(self, message: dict, role: str):
        if role in self.active_connections:
            stale_connections = []
            for connection in list(self.active_connections[role]):
                try:
                    await connection.send_json(message)
                except RuntimeError:
                    stale_connections.append(connection)

            for connection in stale_connections:
                self.disconnect(connection, role)

manager = ConnectionManager()
