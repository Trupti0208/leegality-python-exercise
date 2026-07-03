import pytest
from fastapi.testclient import TestClient


class TestIntegration:
    def test_complete_workflow(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        client.post("/nodes/", json={"name": "ServerD"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerC", "latency": 15.0})
        client.post("/edges/", json={"source": "ServerC", "destination": "ServerD", "latency": 20.0})
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerC", "latency": 50.0})
        
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerD"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_latency"] == 45.0
        assert data["path"] == ["ServerA", "ServerB", "ServerC", "ServerD"]
        
        history_response = client.get("/routes/history")
        assert history_response.status_code == 200
        history_data = history_response.json()
        assert len(history_data) == 1
        
        nodes_response = client.get("/nodes/")
        assert nodes_response.status_code == 200
        nodes_data = nodes_response.json()
        assert len(nodes_data) == 4
        
        edges_response = client.get("/edges/")
        assert edges_response.status_code == 200
        edges_data = edges_response.json()
        assert len(edges_data) == 4

    def test_cascade_delete(self, client):
        node_response = client.post("/nodes/", json={"name": "ServerX"})
        client.post("/nodes/", json={"name": "ServerY"})
        
        edge_response = client.post("/edges/", json={
            "source": "ServerX",
            "destination": "ServerY",
            "latency": 10.0
        })
        
        node_id = node_response.json()["id"]
        
        delete_response = client.delete(f"/nodes/{node_id}")
        assert delete_response.status_code == 204
        
        edges_response = client.get("/edges/")
        edges_data = edges_response.json()
        assert len(edges_data) == 0

    def test_multiple_route_calculations(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerC", "latency": 15.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerC"})
        client.post("/routes/shortest", json={"source": "ServerB", "destination": "ServerC"})
        
        history_response = client.get("/routes/history")
        history_data = history_response.json()
        assert len(history_data) == 3

    def test_complex_graph_routing(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        client.post("/nodes/", json={"name": "ServerD"})
        client.post("/nodes/", json={"name": "ServerE"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 1})
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerC", "latency": 4})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerC", "latency": 2})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerD", "latency": 5})
        client.post("/edges/", json={"source": "ServerC", "destination": "ServerD", "latency": 1})
        client.post("/edges/", json={"source": "ServerD", "destination": "ServerE", "latency": 3})
        
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerE"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_latency"] == 7
        assert data["path"] == ["ServerA", "ServerB", "ServerC", "ServerD", "ServerE"]
