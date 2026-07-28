# Engineering Relationship Register

| Object ID | Object Name | Relationship Type | Related Object ID |
| --- | --- | --- | --- |
| PLT-001 | Plot Boundary | contains | BLD-001 |
| PLT-001 | Plot Boundary | contains | BLD-002 |
| PLT-001 | Plot Boundary | contains | ROA-001 |
| PLT-001 | Plot Boundary | contains | GAT-001 |
| PLT-001 | Plot Boundary | contains | GAT-002 |
| PLT-001 | Plot Boundary | contains | PRK-001 |
| PLT-001 | Plot Boundary | contains | PRK-002 |
| PLT-001 | Plot Boundary | contains | PRK-003 |
| PLT-001 | Plot Boundary | contains | GRN-001 |
| PLT-001 | Plot Boundary | contains | UTL-001 |
| PLT-001 | Plot Boundary | contains | LBL-001 |
| PLT-001 | Plot Boundary | contains | LBL-002 |
| PLT-001 | Plot Boundary | contains | LBL-003 |
| BLD-001 | Phase-1 Front Shed (B) | within | PLT-001 |
| BLD-001 | Phase-1 Front Shed (B) | nearest_road | ROA-001 |
| BLD-001 | Phase-1 Front Shed (B) | connected_utilities | UTL-001 |
| BLD-001 | Phase-1 Front Shed (B) | connected_roads | ROA-001 |
| BLD-001 | Phase-1 Front Shed (B) | nearest_gate | GAT-001 |
| BLD-002 | Rear Shed (C) | within | PLT-001 |
| BLD-002 | Rear Shed (C) | nearest_road | ROA-001 |
| BLD-002 | Rear Shed (C) | connected_utilities | UTL-001 |
| BLD-002 | Rear Shed (C) | connected_roads | ROA-001 |
| BLD-002 | Rear Shed (C) | nearest_gate | GAT-001 |
| BLD-002 | Rear Shed (C) | connected_open_area | GRN-001 |
| ROA-001 | Road 18M Wide | connected_buildings | BLD-001 |
| ROA-001 | Road 18M Wide | connected_buildings | BLD-002 |
| ROA-001 | Road 18M Wide | connected_gates | GAT-001 |
| ROA-001 | Road 18M Wide | connected_gates | GAT-002 |
| GAT-001 | Main Gate | connected_roads | ROA-001 |
| GAT-001 | Main Gate | accessible_buildings | BLD-001 |
| GAT-001 | Main Gate | accessible_buildings | BLD-002 |
| GAT-002 | Main Gate | connected_roads | ROA-001 |
| GAT-002 | Main Gate | accessible_buildings | BLD-001 |
| GAT-002 | Main Gate | accessible_buildings | BLD-002 |
| PRK-001 | 36 Nos. Car Parking | connected_roads | ROA-001 |

## Notes

- Only relationships supported by the existing geometry and annotations were added.
- `nearest_gate` is stored as a single reference.
- `relationships` sections were added to all 14 existing objects.
