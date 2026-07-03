import pytest
from app.repositories.node_repository import NodeRepository
from app.repositories.edge_repository import EdgeRepository
from app.repositories.route_history_repository import RouteHistoryRepository
from app.models.node import Node
from app.models.edge import Edge
from app.models.route_history import RouteHistory
from app.exceptions.exceptions import DuplicateResourceException
from datetime import datetime


class TestNodeRepository:
    def test_create_node(self, db_session):
        repo = NodeRepository(db_session)
        node = repo.create(name="ServerA")
        
        assert node.id is not None
        assert node.name == "ServerA"

    def test_get_node_by_id(self, db_session):
        repo = NodeRepository(db_session)
        node = repo.create(name="ServerB")
        
        found_node = repo.get_by_id(node.id)
        
        assert found_node is not None
        assert found_node.name == "ServerB"

    def test_get_node_by_name(self, db_session):
        repo = NodeRepository(db_session)
        repo.create(name="ServerC")
        
        found_node = repo.get_by_name("ServerC")
        
        assert found_node is not None
        assert found_node.name == "ServerC"

    def test_get_all_nodes(self, db_session):
        repo = NodeRepository(db_session)
        repo.create(name="ServerD")
        repo.create(name="ServerE")
        
        nodes = repo.get_all_ordered()
        
        assert len(nodes) == 2

    def test_exists_by_name(self, db_session):
        repo = NodeRepository(db_session)
        repo.create(name="ServerF")
        
        assert repo.exists_by_name("ServerF") is True
        assert repo.exists_by_name("ServerG") is False

    def test_delete_node(self, db_session):
        repo = NodeRepository(db_session)
        node = repo.create(name="ServerH")
        
        repo.delete(node)
        
        found_node = repo.get_by_id(node.id)
        assert found_node is None


class TestEdgeRepository:
    def test_create_edge(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerA")
        destination = node_repo.create(name="ServerB")
        
        edge_repo = EdgeRepository(db_session)
        edge = edge_repo.create(source_id=source.id, destination_id=destination.id, latency=10.5)
        
        assert edge.id is not None
        assert edge.latency == 10.5

    def test_get_edge_by_node_names(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerC")
        destination = node_repo.create(name="ServerD")
        
        edge_repo = EdgeRepository(db_session)
        edge_repo.create(source_id=source.id, destination_id=destination.id, latency=15.0)
        
        edge = edge_repo.get_by_node_names("ServerC", "ServerD")
        
        assert edge is not None
        assert edge.latency == 15.0

    def test_exists_by_node_names(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerE")
        destination = node_repo.create(name="ServerF")
        
        edge_repo = EdgeRepository(db_session)
        edge_repo.create(source_id=source.id, destination_id=destination.id, latency=20.0)
        
        assert edge_repo.exists_by_node_names("ServerE", "ServerF") is True
        assert edge_repo.exists_by_node_names("ServerE", "ServerG") is False

    def test_get_all_edges(self, db_session):
        node_repo = NodeRepository(db_session)
        source1 = node_repo.create(name="ServerG")
        dest1 = node_repo.create(name="ServerH")
        source2 = node_repo.create(name="ServerI")
        dest2 = node_repo.create(name="ServerJ")
        
        edge_repo = EdgeRepository(db_session)
        edge_repo.create(source_id=source1.id, destination_id=dest1.id, latency=5.0)
        edge_repo.create(source_id=source2.id, destination_id=dest2.id, latency=7.5)
        
        edges = edge_repo.get_all_ordered()
        
        assert len(edges) == 2

    def test_delete_edge(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerK")
        destination = node_repo.create(name="ServerL")
        
        edge_repo = EdgeRepository(db_session)
        edge = edge_repo.create(source_id=source.id, destination_id=destination.id, latency=12.0)
        
        edge_repo.delete(edge)
        
        found_edge = edge_repo.get_by_id(edge.id)
        assert found_edge is None


class TestRouteHistoryRepository:
    def test_create_route_history(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerA")
        destination = node_repo.create(name="ServerB")
        
        route_repo = RouteHistoryRepository(db_session)
        route = route_repo.create_with_path(
            source_id=source.id,
            destination_id=destination.id,
            total_latency=25.5,
            path=["ServerA", "ServerB"]
        )
        
        assert route.id is not None
        assert route.total_latency == 25.5

    def test_get_filtered_by_source(self, db_session):
        node_repo = NodeRepository(db_session)
        source1 = node_repo.create(name="ServerC")
        dest1 = node_repo.create(name="ServerD")
        source2 = node_repo.create(name="ServerE")
        dest2 = node_repo.create(name="ServerF")
        
        route_repo = RouteHistoryRepository(db_session)
        route_repo.create_with_path(source_id=source1.id, destination_id=dest1.id, total_latency=10.0, path=["ServerC", "ServerD"])
        route_repo.create_with_path(source_id=source2.id, destination_id=dest2.id, total_latency=15.0, path=["ServerE", "ServerF"])
        
        routes = route_repo.get_filtered(source="ServerC")
        
        assert len(routes) == 1
        assert routes[0].source_node.name == "ServerC"

    def test_get_filtered_by_destination(self, db_session):
        node_repo = NodeRepository(db_session)
        source1 = node_repo.create(name="ServerG")
        dest1 = node_repo.create(name="ServerH")
        source2 = node_repo.create(name="ServerI")
        dest2 = node_repo.create(name="ServerJ")
        
        route_repo = RouteHistoryRepository(db_session)
        route_repo.create_with_path(source_id=source1.id, destination_id=dest1.id, total_latency=20.0, path=["ServerG", "ServerH"])
        route_repo.create_with_path(source_id=source2.id, destination_id=dest2.id, total_latency=25.0, path=["ServerI", "ServerJ"])
        
        routes = route_repo.get_filtered(destination="ServerH")
        
        assert len(routes) == 1
        assert routes[0].destination_node.name == "ServerH"

    def test_get_filtered_with_limit(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerK")
        dest1 = node_repo.create(name="ServerL")
        dest2 = node_repo.create(name="ServerM")
        
        route_repo = RouteHistoryRepository(db_session)
        route_repo.create_with_path(source_id=source.id, destination_id=dest1.id, total_latency=30.0, path=["ServerK", "ServerL"])
        route_repo.create_with_path(source_id=source.id, destination_id=dest2.id, total_latency=35.0, path=["ServerK", "ServerM"])
        
        routes = route_repo.get_filtered(limit=1)
        
        assert len(routes) == 1

    def test_get_filtered_with_date_range(self, db_session):
        node_repo = NodeRepository(db_session)
        source = node_repo.create(name="ServerN")
        dest = node_repo.create(name="ServerO")
        
        route_repo = RouteHistoryRepository(db_session)
        route_repo.create_with_path(source_id=source.id, destination_id=dest.id, total_latency=40.0, path=["ServerN", "ServerO"])
        
        date_from = datetime.utcnow() - timedelta(days=1)
        date_to = datetime.utcnow() + timedelta(days=1)
        
        routes = route_repo.get_filtered(date_from=date_from, date_to=date_to)
        
        assert len(routes) == 1
