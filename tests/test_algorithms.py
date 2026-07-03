import pytest
from app.algorithms.dijkstra import DijkstraAlgorithm


class TestDijkstraAlgorithm:
    def test_find_shortest_path_simple_graph(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 5), ("C", 1)],
            "B": [("C", 2), ("D", 1)],
            "C": [("B", 3), ("D", 8), ("E", 4)],
            "D": [("E", 6)],
            "E": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "D")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 6
        assert path == ["A", "C", "B", "D"]

    def test_find_shortest_path_direct_connection(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 10)],
            "B": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "B")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 10
        assert path == ["A", "B"]

    def test_find_shortest_path_no_path(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 5)],
            "B": [],
            "C": [("D", 3)],
            "D": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "D")
        
        assert result is None

    def test_find_shortest_path_start_not_in_graph(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "B": [("C", 5)],
            "C": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "C")
        
        assert result is None

    def test_find_shortest_path_end_not_in_graph(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 5)],
            "B": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "C")
        
        assert result is None

    def test_find_shortest_path_same_node(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 5)],
            "B": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "A")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 0
        assert path == ["A"]

    def test_find_shortest_path_complex_graph(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "ServerA": [("ServerB", 10), ("ServerC", 15)],
            "ServerB": [("ServerD", 12), ("ServerE", 15)],
            "ServerC": [("ServerE", 10)],
            "ServerD": [("ServerF", 10), ("ServerE", 2)],
            "ServerE": [("ServerF", 5)],
            "ServerF": []
        }

        result = dijkstra.find_shortest_path(graph, "ServerA", "ServerF")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 27
        assert path == ["ServerA", "ServerB", "ServerD", "E", "F"]

    def test_find_shortest_path_multiple_paths(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": [("B", 1), ("C", 4)],
            "B": [("C", 2), ("D", 5)],
            "C": [("D", 1)],
            "D": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "D")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 4
        assert path == ["A", "B", "C", "D"]

    def test_find_shortest_path_empty_graph(self):
        dijkstra = DijkstraAlgorithm()
        graph = {}

        result = dijkstra.find_shortest_path(graph, "A", "B")
        
        assert result is None

    def test_find_shortest_path_single_node(self):
        dijkstra = DijkstraAlgorithm()
        graph = {
            "A": []
        }

        result = dijkstra.find_shortest_path(graph, "A", "A")
        
        assert result is not None
        total_latency, path = result
        assert total_latency == 0
        assert path == ["A"]
