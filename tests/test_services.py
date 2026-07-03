import pytest
from datetime import datetime, timedelta
from app.services.node_service import NodeService
from app.services.edge_service import EdgeService
from app.services.route_service import RouteService
from app.schemas.node import NodeCreate
from app.schemas.edge import EdgeCreate
from app.schemas.route import ShortestRouteRequest, RouteHistoryFilters
from app.exceptions.exceptions import DuplicateResourceException, ResourceNotFoundException, NoPathExistsException


class TestNodeService:
    def test_create_node(self, db_session):
        service = NodeService(db_session)
        node_data = NodeCreate(name="ServerA")
        
        node = service.create_node(node_data)
        
        assert node.id is not None
        assert node.name == "ServerA"

    def test_create_duplicate_node(self, db_session):
        service = NodeService(db_session)
        node_data = NodeCreate(name="ServerB")
        service.create_node(node_data)
        
        with pytest.raises(DuplicateResourceException):
            service.create_node(node_data)

    def test_get_node_by_id(self, db_session):
        service = NodeService(db_session)
        node_data = NodeCreate(name="ServerC")
        created_node = service.create_node(node_data)
        
        node = service.get_node_by_id(created_node.id)
        
        assert node.name == "ServerC"

    def test_get_node_by_id_not_found(self, db_session):
        service = NodeService(db_session)
        
        with pytest.raises(ResourceNotFoundException):
            service.get_node_by_id(999)

    def test_get_node_by_name(self, db_session):
        service = NodeService(db_session)
        node_data = NodeCreate(name="ServerD")
        service.create_node(node_data)
        
        node = service.get_node_by_name("ServerD")
        
        assert node.name == "ServerD"

    def test_get_all_nodes(self, db_session):
        service = NodeService(db_session)
        service.create_node(NodeCreate(name="ServerE"))
        service.create_node(NodeCreate(name="ServerF"))
        
        nodes = service.get_all_nodes()
        
        assert len(nodes) == 2

    def test_delete_node(self, db_session):
        service = NodeService(db_session)
        node_data = NodeCreate(name="ServerG")
        created_node = service.create_node(node_data)
        
        service.delete_node(created_node.id)
        
        with pytest.raises(ResourceNotFoundException):
            service.get_node_by_id(created_node.id)

    def test_delete_node_not_found(self, db_session):
        service = NodeService(db_session)
        
        with pytest.raises(ResourceNotFoundException):
            service.delete_node(999)


class TestEdgeService:
    def test_create_edge(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        
        edge_data = EdgeCreate(source="ServerA", destination="ServerB", latency=10.5)
        
        edge = service.create_edge(edge_data)
        
        assert edge.id is not None
        assert edge.source == "ServerA"
        assert edge.destination == "ServerB"
        assert edge.latency == 10.5

    def test_create_edge_source_not_found(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerB"))
        
        edge_data = EdgeCreate(source="ServerA", destination="ServerB", latency=10.5)
        
        with pytest.raises(ResourceNotFoundException):
            service.create_edge(edge_data)

    def test_create_edge_destination_not_found(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        
        edge_data = EdgeCreate(source="ServerA", destination="ServerB", latency=10.5)
        
        with pytest.raises(ResourceNotFoundException):
            service.create_edge(edge_data)

    def test_create_duplicate_edge(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerC"))
        node_service.create_node(NodeCreate(name="ServerD"))
        
        edge_data = EdgeCreate(source="ServerC", destination="ServerD", latency=15.0)
        service.create_edge(edge_data)
        
        with pytest.raises(DuplicateResourceException):
            service.create_edge(edge_data)

    def test_get_all_edges(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerE"))
        node_service.create_node(NodeCreate(name="ServerF"))
        node_service.create_node(NodeCreate(name="ServerG"))
        
        service.create_edge(EdgeCreate(source="ServerE", destination="ServerF", latency=5.0))
        service.create_edge(EdgeCreate(source="ServerF", destination="ServerG", latency=7.5))
        
        edges = service.get_all_edges()
        
        assert len(edges) == 2

    def test_delete_edge(self, db_session):
        service = EdgeService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerH"))
        node_service.create_node(NodeCreate(name="ServerI"))
        
        edge = service.create_edge(EdgeCreate(source="ServerH", destination="ServerI", latency=12.0))
        
        service.delete_edge(edge.id)
        
        with pytest.raises(ResourceNotFoundException):
            service.get_edge_by_id(edge.id)


class TestRouteService:
    def test_find_shortest_route(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        node_service.create_node(NodeCreate(name="ServerC"))
        
        edge_service = EdgeService(db_session)
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerB", latency=10.0))
        edge_service.create_edge(EdgeCreate(source="ServerB", destination="ServerC", latency=15.0))
        
        request = ShortestRouteRequest(source="ServerA", destination="ServerC")
        
        result = service.find_shortest_route(request)
        
        assert result.total_latency == 25.0
        assert result.path == ["ServerA", "ServerB", "ServerC"]

    def test_find_shortest_route_source_not_found(self, db_session):
        service = RouteService(db_session)
        
        request = ShortestRouteRequest(source="ServerA", destination="ServerB")
        
        with pytest.raises(ResourceNotFoundException):
            service.find_shortest_route(request)

    def test_find_shortest_route_destination_not_found(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        
        request = ShortestRouteRequest(source="ServerA", destination="ServerB")
        
        with pytest.raises(ResourceNotFoundException):
            service.find_shortest_route(request)

    def test_find_shortest_route_no_path(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        node_service.create_node(NodeCreate(name="ServerC"))
        
        edge_service = EdgeService(db_session)
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerB", latency=10.0))
        
        request = ShortestRouteRequest(source="ServerA", destination="ServerC")
        
        with pytest.raises(NoPathExistsException):
            service.find_shortest_route(request)

    def test_get_route_history(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        
        edge_service = EdgeService(db_session)
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerB", latency=10.0))
        
        request = ShortestRouteRequest(source="ServerA", destination="ServerB")
        service.find_shortest_route(request)
        
        filters = RouteHistoryFilters()
        history = service.get_route_history(filters)
        
        assert len(history) == 1
        assert history[0].source == "ServerA"
        assert history[0].destination == "ServerB"

    def test_get_route_history_filtered_by_source(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        node_service.create_node(NodeCreate(name="ServerC"))
        
        edge_service = EdgeService(db_session)
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerB", latency=10.0))
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerC", latency=15.0))
        
        service.find_shortest_route(ShortestRouteRequest(source="ServerA", destination="ServerB"))
        service.find_shortest_route(ShortestRouteRequest(source="ServerA", destination="ServerC"))
        
        filters = RouteHistoryFilters(source="ServerA")
        history = service.get_route_history(filters)
        
        assert len(history) == 2

    def test_get_route_history_with_limit(self, db_session):
        service = RouteService(db_session)
        
        node_service = NodeService(db_session)
        node_service.create_node(NodeCreate(name="ServerA"))
        node_service.create_node(NodeCreate(name="ServerB"))
        node_service.create_node(NodeCreate(name="ServerC"))
        
        edge_service = EdgeService(db_session)
        edge_service.create_edge(EdgeCreate(source="ServerA", destination="ServerB", latency=10.0))
        edge_service.create_edge(EdgeCreate(source="ServerB", destination="ServerC", latency=15.0))
        
        service.find_shortest_route(ShortestRouteRequest(source="ServerA", destination="ServerB"))
        service.find_shortest_route(ShortestRouteRequest(source="ServerA", destination="ServerC"))
        
        filters = RouteHistoryFilters(limit=1)
        history = service.get_route_history(filters)
        
        assert len(history) == 1
