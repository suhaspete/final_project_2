"""
Knowledge Graph Module
=======================
This module builds a knowledge graph representation of maintenance relationships.

Key Responsibilities Demonstrated:
- Knowledge representation and graph databases
- Relationship mapping between entities
- Graph-based insights and queries

Author: Technical Data Automation Engineer Candidate
"""

import pandas as pd
import networkx as nx
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt


class MaintenanceKnowledgeGraph:
    """
    Builds and analyzes a knowledge graph of maintenance relationships.
    
    Demonstrates:
    - Graph-based knowledge representation
    - Entity relationship modeling
    - Graph analytics and insights
    """
    
    def __init__(self, data_path):
        """Initialize knowledge graph builder."""
        self.data_path = data_path
        self.df = None
        self.graph = nx.DiGraph()
        self.insights = {}
        
    def load_data(self):
        """Load maintenance data."""
        try:
            self.df = pd.read_csv(self.data_path)
            print(f"✓ Loaded {len(self.df)} records for knowledge graph")
            return True
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            return False
    
    def build_graph(self):
        """
        Build knowledge graph from maintenance data.
        
        Graph Structure:
        - Nodes: Systems, Subsystems, Tasks, Components, Skills
        - Edges: Relationships between entities
        """
        print("\nBuilding knowledge graph...")
        
        node_count = 0
        edge_count = 0
        
        for idx, row in self.df.iterrows():
            task_id = row['task_number']
            
            # Add Task node
            self.graph.add_node(
                task_id,
                type='Task',
                title=row['title'],
                criticality=row.get('criticality', 'Unknown'),
                man_hours=row.get('estimated_man_hours', 0)
            )
            node_count += 1
            
            # Add System node and relationship
            system = row['system']
            if not self.graph.has_node(system):
                self.graph.add_node(system, type='System')
                node_count += 1
            self.graph.add_edge(task_id, system, relationship='belongs_to_system')
            edge_count += 1
            
            # Add Subsystem node and relationships
            subsystem = row['subsystem']
            subsystem_id = f"{system}::{subsystem}"
            if not self.graph.has_node(subsystem_id):
                self.graph.add_node(subsystem_id, type='Subsystem', name=subsystem)
                node_count += 1
            self.graph.add_edge(task_id, subsystem_id, relationship='belongs_to_subsystem')
            self.graph.add_edge(subsystem_id, system, relationship='part_of_system')
            edge_count += 2
            
            # Add Skill node and relationship
            skill = row['skill_level']
            if not self.graph.has_node(skill):
                self.graph.add_node(skill, type='Skill')
                node_count += 1
            self.graph.add_edge(task_id, skill, relationship='requires_skill')
            edge_count += 1
            
            # Add Task Type node and relationship
            task_type = row['task_type']
            if not self.graph.has_node(task_type):
                self.graph.add_node(task_type, type='TaskType')
                node_count += 1
            self.graph.add_edge(task_id, task_type, relationship='is_type')
            edge_count += 1
        
        print(f"✓ Built knowledge graph with {node_count} nodes and {edge_count} edges")
        
        return self.graph
    
    def analyze_graph_structure(self):
        """
        Analyze the structure of the knowledge graph.
        
        Provides insights into:
        - Node degree distribution
        - Central entities
        - Graph connectivity
        """
        print("\nAnalyzing graph structure...")
        
        # Node type distribution
        node_types = {}
        for node, data in self.graph.nodes(data=True):
            node_type = data.get('type', 'Unknown')
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        # Degree centrality (most connected nodes)
        degree_centrality = nx.degree_centrality(self.graph)
        top_central_nodes = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # In-degree (most referenced entities)
        in_degrees = dict(self.graph.in_degree())
        top_referenced = sorted(in_degrees.items(), key=lambda x: x[1], reverse=True)[:10]
        
        self.insights['graph_structure'] = {
            'total_nodes': self.graph.number_of_nodes(),
            'total_edges': self.graph.number_of_edges(),
            'node_type_distribution': node_types,
            'top_central_nodes': [{'node': n, 'centrality': round(c, 3)} for n, c in top_central_nodes[:5]],
            'top_referenced_entities': [{'entity': n, 'references': c} for n, c in top_referenced[:5]]
        }
        
        print(f"✓ Graph analysis complete")
        print(f"  Total nodes: {self.graph.number_of_nodes()}")
        print(f"  Total edges: {self.graph.number_of_edges()}")
        print(f"  Node types: {node_types}")
        
        return self.insights['graph_structure']
    
    def find_critical_paths(self):
        """
        Identify critical paths in the maintenance network.
        
        Finds systems with the most critical tasks.
        """
        print("\nIdentifying critical paths...")
        
        system_criticality = {}
        
        for node, data in self.graph.nodes(data=True):
            if data.get('type') == 'System':
                # Find all tasks connected to this system
                predecessors = list(self.graph.predecessors(node))
                critical_count = 0
                total_man_hours = 0
                
                for pred in predecessors:
                    pred_data = self.graph.nodes[pred]
                    if pred_data.get('type') == 'Task':
                        if pred_data.get('criticality') in ['Critical', 'High']:
                            critical_count += 1
                        total_man_hours += pred_data.get('man_hours', 0)
                
                system_criticality[node] = {
                    'critical_tasks': critical_count,
                    'total_tasks': len(predecessors),
                    'total_man_hours': round(total_man_hours, 2)
                }
        
        # Sort by critical tasks
        sorted_systems = sorted(
            system_criticality.items(),
            key=lambda x: x[1]['critical_tasks'],
            reverse=True
        )
        
        self.insights['critical_paths'] = dict(sorted_systems[:5])
        
        print(f"✓ Identified critical paths")
        for system, data in sorted_systems[:3]:
            print(f"  - {system}: {data['critical_tasks']} critical tasks")
        
        return system_criticality
    
    def find_skill_dependencies(self):
        """
        Analyze skill requirements across the maintenance network.
        
        Identifies which skills are most in-demand.
        """
        print("\nAnalyzing skill dependencies...")
        
        skill_demand = {}
        
        for node, data in self.graph.nodes(data=True):
            if data.get('type') == 'Skill':
                # Find all tasks requiring this skill
                predecessors = list(self.graph.predecessors(node))
                
                total_man_hours = 0
                task_count = len(predecessors)
                
                for pred in predecessors:
                    pred_data = self.graph.nodes[pred]
                    if pred_data.get('type') == 'Task':
                        total_man_hours += pred_data.get('man_hours', 0)
                
                skill_demand[node] = {
                    'task_count': task_count,
                    'total_man_hours': round(total_man_hours, 2),
                    'avg_man_hours_per_task': round(total_man_hours / max(task_count, 1), 2)
                }
        
        # Sort by total man-hours
        sorted_skills = sorted(
            skill_demand.items(),
            key=lambda x: x[1]['total_man_hours'],
            reverse=True
        )
        
        self.insights['skill_dependencies'] = dict(sorted_skills)
        
        print(f"✓ Analyzed skill dependencies")
        for skill, data in sorted_skills:
            print(f"  - {skill}: {data['task_count']} tasks, {data['total_man_hours']} man-hours")
        
        return skill_demand
    
    def query_related_tasks(self, system_name):
        """
        Query all tasks related to a specific system.
        
        Args:
            system_name (str): Name of the system
            
        Returns:
            list: Related task IDs
        """
        if not self.graph.has_node(system_name):
            print(f"✗ System '{system_name}' not found in graph")
            return []
        
        # Find all tasks connected to this system
        related_tasks = [
            node for node in self.graph.predecessors(system_name)
            if self.graph.nodes[node].get('type') == 'Task'
        ]
        
        return related_tasks
    
    def export_graph_data(self, output_path):
        """
        Export graph data in JSON format for visualization tools.
        """
        graph_data = {
            'nodes': [],
            'edges': []
        }
        
        # Export nodes
        for node, data in self.graph.nodes(data=True):
            node_data = {'id': node}
            node_data.update(data)
            graph_data['nodes'].append(node_data)
        
        # Export edges
        for source, target, data in self.graph.edges(data=True):
            edge_data = {
                'source': source,
                'target': target
            }
            edge_data.update(data)
            graph_data['edges'].append(edge_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Exported graph data to: {output_path}")
    
    def visualize_graph_sample(self, output_path, max_nodes=30):
        """
        Create a simple visualization of a graph sample.
        
        Args:
            output_path (str): Path to save the visualization
            max_nodes (int): Maximum nodes to visualize
        """
        print(f"\nCreating graph visualization (sample of {max_nodes} nodes)...")
        
        # Create a subgraph with limited nodes
        nodes_to_plot = list(self.graph.nodes())[:max_nodes]
        subgraph = self.graph.subgraph(nodes_to_plot)
        
        # Set up the plot
        plt.figure(figsize=(14, 10))
        
        # Define node colors by type
        node_colors = []
        for node in subgraph.nodes():
            node_type = self.graph.nodes[node].get('type', 'Unknown')
            color_map = {
                'Task': '#FF6B6B',
                'System': '#4ECDC4',
                'Subsystem': '#45B7D1',
                'Skill': '#FFA07A',
                'TaskType': '#98D8C8'
            }
            node_colors.append(color_map.get(node_type, '#CCCCCC'))
        
        # Create layout
        pos = nx.spring_layout(subgraph, k=0.5, iterations=50)
        
        # Draw the graph
        nx.draw_networkx_nodes(subgraph, pos, node_color=node_colors, 
                              node_size=500, alpha=0.8)
        nx.draw_networkx_edges(subgraph, pos, alpha=0.3, arrows=True,
                              arrowsize=10, edge_color='gray')
        nx.draw_networkx_labels(subgraph, pos, font_size=6, font_weight='bold')
        
        plt.title('Maintenance Knowledge Graph (Sample)', fontsize=16, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Saved visualization to: {output_path}")
    
    def save_insights(self, output_path):
        """Save knowledge graph insights."""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.insights, f, indent=2, ensure_ascii=False)
        print(f"✓ Saved insights to: {output_path}")


def main():
    """Main execution demonstrating knowledge graph pipeline."""
    print("=" * 60)
    print("Knowledge Graph Pipeline")
    print("=" * 60)
    
    # Initialize knowledge graph
    data_path = Path('data/processed/nlp_enhanced_tasks.csv')
    kg = MaintenanceKnowledgeGraph(data_path)
    
    # Execute pipeline
    if kg.load_data():
        kg.build_graph()
        kg.analyze_graph_structure()
        kg.find_critical_paths()
        kg.find_skill_dependencies()
        
        # Save results
        Path('data/processed').mkdir(parents=True, exist_ok=True)
        kg.export_graph_data('data/processed/knowledge_graph.json')
        kg.save_insights('data/processed/graph_insights.json')
        kg.visualize_graph_sample('data/processed/knowledge_graph_viz.png')
        
        print("\n" + "=" * 60)
        print("KNOWLEDGE GRAPH SUMMARY")
        print("=" * 60)
        print(f"Total nodes: {kg.graph.number_of_nodes()}")
        print(f"Total edges: {kg.graph.number_of_edges()}")
        print(f"Graph density: {nx.density(kg.graph):.3f}")
        
        print("\n✓ Knowledge graph pipeline completed successfully!")
        print("\n💡 Business Value:")
        print("  - Visual representation of maintenance relationships")
        print("  - Identify critical system dependencies")
        print("  - Optimize skill allocation and training")
        print("  - Enable graph-based queries and recommendations")


if __name__ == "__main__":
    main()
