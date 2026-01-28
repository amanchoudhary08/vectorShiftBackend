from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
from collections import defaultdict, deque
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------
# Data models
# -------------------------

class Node(BaseModel):
    id: str


class Edge(BaseModel):
    source: str
    target: str


class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]


# -------------------------
# Helpers
# -------------------------

def is_dag(nodes: List[Node], edges: List[Edge]) -> bool:
    """
    Check if the graph is a Directed Acyclic Graph (DAG).
    Uses Kahn's algorithm (topological sort).
    Returns True if DAG, False if contains cycles or invalid.
    """
    # Initialize in_degree for ALL nodes (including isolated ones)
    graph = defaultdict(list)
    in_degree = {node.id: 0 for node in nodes}

    # Build adjacency list and calculate in-degrees
    for edge in edges:
        # Validate that edge endpoints exist in nodes
        if edge.source not in in_degree or edge.target not in in_degree:
            # Edge references non-existent node
            return False
        
        graph[edge.source].append(edge.target)
        in_degree[edge.target] += 1

    # Start with all nodes that have no incoming edges
    queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
    visited = 0

    while queue:
        current = queue.popleft()
        visited += 1
        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # If we visited all nodes, it's a DAG
    return visited == len(nodes)


# -------------------------
# Routes
# -------------------------

@app.get("/")
def read_root():
    return {"Ping": "Pong"}


@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    dag = is_dag(pipeline.nodes, pipeline.edges)

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag
    }
