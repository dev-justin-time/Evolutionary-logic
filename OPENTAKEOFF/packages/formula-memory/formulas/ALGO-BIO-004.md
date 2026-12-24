# ALGO-BIO-004: Morphogenetic Graph Grammar for Structural Growth

Math foundation: L-Systems, Graph Grammars, Reaction-Diffusion (Turing Patterns), Calculus of Variations.
Core equation: du/dt = D_u * laplacian(u) + f(u,v).

Purpose: Generate optimal structural topologies by simulating biological growth rules constrained by physical stress tensors.

Overlooked use case: HVAC duct routing by treating airflow as nutrient and duct walls as organism growing toward nutrient via chemotaxis.

Mutation hook: If structure exceeds yield strength, mutate D_u, D_v to increase local material thickness in high-stress regions.