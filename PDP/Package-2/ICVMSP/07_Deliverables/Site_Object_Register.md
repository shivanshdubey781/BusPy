# Site Object Register

| Object ID | Name | Category | Geometry Type | Coordinates | Parent Object | Drawing Reference | Revision | Status | Remarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SITE-001 | Site Boundary | Boundary | polygon | [[0, 0], [150, 0], [150, 111], [0, 111]] | NULL | SMR-001 | Rev-00 | Existing | Controlled site boundary derived from the site master plan. |
| NDR-001 | North Direction | Orientation | point | [[12, 104]] | SITE-001 | SMR-001 | Rev-00 | Existing | North marker shown on the site plan. |
| FST-001 | Front Setback | Setback | polygon | [[0, 0], [150, 0], [150, 20], [0, 20]] | SITE-001 | SMR-001 | Rev-00 | Existing | Front setback band indicated in the site plan. |
| RST-001 | Rear Setback | Setback | polygon | [[0, 95.7], [150, 95.7], [150, 111], [0, 111]] | SITE-001 | SMR-001 | Rev-00 | Existing | Rear setback band indicated in the site plan. |
| LST-001 | Left Setback | Setback | polygon | [[0, 0], [6, 0], [6, 111], [0, 111]] | SITE-001 | SMR-001 | Rev-00 | Existing | Left setback band indicated in the site plan. |
| RGT-001 | Right Setback | Setback | polygon | [[140, 0], [150, 0], [150, 111], [140, 111]] | SITE-001 | SMR-001 | Rev-00 | Existing | Right setback band indicated in the site plan. |
| PKG-001 | Parking Area | Circulation | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Existing | Aggregate parking zone referenced by the site plan parking counts. |
| PHS-001 | Phase-1 | Phase Area | polygon | [[18, 20], [104.95, 20], [104.95, 58.5], [18, 58.5]] | SITE-001 | SMR-001 | Rev-00 | Existing | Phase-1 zone aligned to the front shed on the site plan. |
| PHS-002 | Phase-2 | Phase Area | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Phase-2 is not explicitly depicted in the supplied source documents. |
| PHS-003 | Phase-3 | Phase Area | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Phase-3 is not explicitly depicted in the supplied source documents. |
| RMP-001 | Ramp | Access | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Ramp is not clearly delineated in the supplied source documents. |
| DCK-001 | Dock Levelers | Logistics | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Dock levelers are not explicitly shown in the supplied source documents. |
| CAN-001 | Canopies | Site Structure | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Canopies are not explicitly shown in the supplied source documents. |
| TNK-001 | Fire Water Tank | Utility Asset | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Seed | Utility seed object requested by the site integration scope. |
| TNK-002 | Domestic Water Tank | Utility Asset | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Seed | Utility seed object requested by the site integration scope. |
| TNK-003 | Combined Water Tank | Utility Asset | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Seed | Utility seed object requested by the site integration scope. |
| TLB-001 | Toilet Block | Support Block | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Toilet block is not explicitly shown in the supplied source documents. |
| CHG-001 | Changing Room | Support Block | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Changing room is not explicitly shown in the supplied source documents. |
| JAN-001 | Janitor Room | Support Block | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Janitor room is not explicitly shown in the supplied source documents. |
| DRW-001 | Drinking Water Area | Support Block | polygon | NULL | SITE-001 | SMR-001 | Rev-00 | Reserved | Drinking water area is not explicitly shown in the supplied source documents. |

## Linked Package-2 Objects

| Object ID | Object Name | Object Type |
| --- | --- | --- |
| PLT-001 | Plot Boundary | Plot Boundary |
| BLD-001 | Phase-1 Front Shed (B) | Fabrication Shop |
| BLD-002 | Rear Shed (C) | Rear Shed |
| ROA-001 | Road 18M Wide | Road |
| GAT-001 | Main Gate | Gate |
| GAT-002 | Main Gate | Gate |
| PRK-001 | 36 Nos. Car Parking | Parking |
| PRK-002 | 30 Nos. Two Wheeler Parking | Parking |
| PRK-003 | 8 Nos. Car Parking | Parking |
| GRN-001 | Existing Plantation | Green Area |
| UTL-001 | Right Side Setback Utility Corridor | Utility Corridor |
| LBL-001 | Phase-1 Front Shed (B) | Label |
| LBL-002 | Rear Shed (C) | Label |
| LBL-003 | Existing Plantation | Label |
