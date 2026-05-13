import pytest
from unittest.mock import patch, mock_open
from RoadNetwork import RoadNetwork


class MockTimeOfDay:
    def __init__(self):
        self.col_index = 2
        self.multiplier = 1.0

@pytest.fixture
def network():
    return RoadNetwork()

@pytest.fixture
def mock_csv_data():
    return "node_a,node_b,weight\nA,B,10\nB,C,20\nA,C,50"

def test_build_graph(network):
    time_info = MockTimeOfDay()
    time_info.col_index = 3  
    time_info.multiplier = 1.0

    mock_csv_data = "od,do,dist,rano,popoludnie,wieczor\n" \
                    "A,B,5,10.0,15.0,20.0"
    
    with patch("builtins.open", mock_open(read_data=mock_csv_data)):
        network.build_graph("fake.csv", time_info)
    
    # len(row) < 6 passed
    assert "A" in network.graph
    assert network.graph["A"]["B"] == 10.0
    print("Test build_graph passed!")

def test_find_shortest_way_success(network):
    network.graph = {
        'A': {'B': 10, 'C': 50},
        'B': {'A': 10, 'C': 20},
        'C': {'A': 50, 'B': 20}
    }
    
    # Sciezka  A -> B -> C (10 + 20 = 30) krotsza niz A -> C (50)
    dist, path = network.find_shortest_way('A', 'C')
    assert dist == 30
    assert path == ['A', 'B', 'C']

def test_find_shortest_way_no_path(network):
    """Sprawdzenie gdy miasta nie sa polaczone"""
    network.graph = {
        'A': {'B': 10},
        'B': {'A': 10},
        'Z': {'X': 5}
    }
    dist, path = network.find_shortest_way('A', 'Z')
    assert dist == float('inf')
    assert path == []

def test_find_main_arteries(network):
    """Sprawdzenie Prima"""
    network.graph = {
        'A': {'B': 1, 'C': 10},
        'B': {'A': 1, 'C': 2},
        'C': {'A': 10, 'B': 2}
    }
    # (A-B, weight 1) i (B-C, weight 2) = 3
    edges, total_cost = network.find_main_arteries('A')
    
    assert total_cost == 3
    assert len(edges) == 2