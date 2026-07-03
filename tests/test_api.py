import pytest
from fastapi.testclient import TestClient


class TestNodeAPI:
    def test_create_node(self, client):
        response = client.post("/nodes/", json={"name": "ServerA"})
        
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["name"] == "ServerA"

    def test_create_node_missing_name(self, client):
        response = client.post("/nodes/", json={})
        
        assert response.status_code == 422

    def test_create_duplicate_node(self, client):
        client.post("/nodes/", json={"name": "ServerB"})
        response = client.post("/nodes/", json={"name": "ServerB"})
        
        assert response.status_code == 409

    def test_get_nodes(self, client):
        client.post("/nodes/", json={"name": "ServerC"})
        client.post("/nodes/", json={"name": "ServerD"})
        
        response = client.get("/nodes/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_delete_node(self, client):
        create_response = client.post("/nodes/", json={"name": "ServerE"})
        node_id = create_response.json()["id"]
        
        response = client.delete(f"/nodes/{node_id}")
        
        assert response.status_code == 204

    def test_delete_node_not_found(self, client):
        response = client.delete("/nodes/999")
        
        assert response.status_code == 404


class TestEdgeAPI:
    def test_create_edge(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        
        response = client.post("/edges/", json={
            "source": "ServerA",
            "destination": "ServerB",
            "latency": 10.5
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["source"] == "ServerA"
        assert data["destination"] == "ServerB"
        assert data["latency"] == 10.5

    def test_create_edge_missing_source(self, client):
        client.post("/nodes/", json={"name": "ServerB"})
        
        response = client.post("/edges/", json={
            "destination": "ServerB",
            "latency": 10.5
        })
        
        assert response.status_code == 422

    def test_create_edge_missing_destination(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        
        response = client.post("/edges/", json={
            "source": "ServerA",
            "latency": 10.5
        })
        
        assert response.status_code == 422

    def test_create_edge_source_not_found(self, client):
        client.post("/nodes/", json={"name": "ServerB"})
        
        response = client.post("/edges/", json={
            "source": "ServerA",
            "destination": "ServerB",
            "latency": 10.5
        })
        
        assert response.status_code == 404

    def test_create_edge_destination_not_found(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        
        response = client.post("/edges/", json={
            "source": "ServerA",
            "destination": "ServerB",
            "latency": 10.5
        })
        
        assert response.status_code == 404

    def test_create_edge_invalid_latency(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        
        response = client.post("/edges/", json={
            "source": "ServerA",
            "destination": "ServerB",
            "latency": -5.0
        })
        
        assert response.status_code == 422

    def test_create_duplicate_edge(self, client):
        client.post("/nodes/", json={"name": "ServerC"})
        client.post("/nodes/", json={"name": "ServerD"})
        
        client.post("/edges/", json={
            "source": "ServerC",
            "destination": "ServerD",
            "latency": 15.0
        })
        
        response = client.post("/edges/", json={
            "source": "ServerC",
            "destination": "ServerD",
            "latency": 20.0
        })
        
        assert response.status_code == 409

    def test_get_edges(self, client):
        client.post("/nodes/", json={"name": "ServerE"})
        client.post("/nodes/", json={"name": "ServerF"})
        client.post("/nodes/", json={"name": "ServerG"})
        
        client.post("/edges/", json={"source": "ServerE", "destination": "ServerF", "latency": 5.0})
        client.post("/edges/", json={"source": "ServerF", "destination": "ServerG", "latency": 7.5})
        
        response = client.get("/edges/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_delete_edge(self, client):
        client.post("/nodes/", json={"name": "ServerH"})
        client.post("/nodes/", json={"name": "ServerI"})
        
        create_response = client.post("/edges/", json={
            "source": "ServerH",
            "destination": "ServerI",
            "latency": 12.0
        })
        edge_id = create_response.json()["id"]
        
        response = client.delete(f"/edges/{edge_id}")
        
        assert response.status_code == 204

    def test_delete_edge_not_found(self, client):
        response = client.delete("/edges/999")
        
        assert response.status_code == 404


class TestRouteAPI:
    def test_find_shortest_route(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerC", "latency": 15.0})
        
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerC"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_latency"] == 25.0
        assert data["path"] == ["ServerA", "ServerB", "ServerC"]

    def test_find_shortest_route_source_not_found(self, client):
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerB"
        })
        
        assert response.status_code == 404

    def test_find_shortest_route_destination_not_found(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerB"
        })
        
        assert response.status_code == 404

    def test_find_shortest_route_no_path(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        
        response = client.post("/routes/shortest", json={
            "source": "ServerA",
            "destination": "ServerC"
        })
        
        assert response.status_code == 404
        data = response.json()
        assert "No path exists" in data["error"]

    def test_get_route_history(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        
        response = client.get("/routes/history")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["source"] == "ServerA"
        assert data[0]["destination"] == "ServerB"

    def test_get_route_history_filtered_by_source(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerC", "latency": 15.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerC"})
        
        response = client.get("/routes/history?source=ServerA")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_route_history_filtered_by_destination(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerC", "destination": "ServerB", "latency": 15.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        client.post("/routes/shortest", json={"source": "ServerC", "destination": "ServerB"})
        
        response = client.get("/routes/history?destination=ServerB")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_route_history_with_limit(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        client.post("/nodes/", json={"name": "ServerC"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        client.post("/edges/", json={"source": "ServerB", "destination": "ServerC", "latency": 15.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerC"})
        
        response = client.get("/routes/history?limit=1")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1

    def test_get_route_history_with_date_range(self, client):
        client.post("/nodes/", json={"name": "ServerA"})
        client.post("/nodes/", json={"name": "ServerB"})
        
        client.post("/edges/", json={"source": "ServerA", "destination": "ServerB", "latency": 10.0})
        
        client.post("/routes/shortest", json={"source": "ServerA", "destination": "ServerB"})
        
        from datetime import datetime, timedelta
        date_from = (datetime.utcnow() - timedelta(days=1)).isoformat()
        date_to = (datetime.utcnow() + timedelta(days=1)).isoformat()
        
        response = client.get(f"/routes/history?date_from={date_from}&date_to={date_to}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1


class TestRootEndpoints:
    def test_root(self, client):
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    def test_health_check(self, client):
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
