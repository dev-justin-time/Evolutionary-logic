# BIM Export Master Documentation

## Structural Wall Framing Manifest
| Category | Wall Name | Coordinates (Start -> End) | Length (ft) | Classification | Est Stud Qty |
| --- | --- | --- | --- | --- | --- |
| Exterior_Perimeter | Rear Endwall (Left) | (0,15) -> (0,80) | 29.25 | Load-Bearing | 24 |
| Exterior_Perimeter | Right Sidewall (Top Main) | (15,80) -> (85,80) | 31.5 | Load-Bearing | 26 |
| Exterior_Perimeter | Front Endwall (Right) | (85,15) -> (85,80) | 29.25 | Load-Bearing | 24 |
| Exterior_Perimeter | Left Sidewall (Bottom Main) | (15,15) -> (85,15) | 31.5 | Load-Bearing | 26 |
| Left_Zone_Partitions | Game Room Wall | (15,65) -> (35,65) | 9.0 | Partition | 9 |
| Left_Zone_Partitions | Owner Bedroom Wall | (15,30) -> (40,30) | 11.25 | Partition | 11 |
| Left_Zone_Partitions | Walk-In Closet Divider | (15,45) -> (30,45) | 6.75 | Partition | 8 |
| Central_Utility_Core | Main Kitchen Framing Line | (35,55) -> (55,55) | 9.0 | Plumbing/Electrical Wet Wall | 9 |
| Central_Utility_Core | Third Bathroom Wall | (35,30) -> (45,30) | 4.5 | Wet Wall Partition | 6 |
| Central_Utility_Core | Laundry Room Enclosure | (45,30) -> (55,30) | 4.5 | Vibration Shield Wall | 6 |
| Right_Zone_Partitions | Second Living Room / Kitchen Divider | (55,50) -> (85,50) | 13.5 | Partition | 13 |
| Right_Zone_Partitions | Second Bedroom Wall | (55,30) -> (85,30) | 13.5 | Partition | 13 |
| Right_Zone_Partitions | Second Bathroom Enclosure | (75,15) -> (75,30) | 6.75 | Wet Wall Partition | 8 |

## Electrical Switch & Loop Specifications
| Room/Zone | Switch Location Description | Connected Fixtures | Circuit Capacity |
| --- | --- | --- | --- |
| Main_Living_Room | Near Entry Face door frame & interior partition wall | Ceiling Fan (Center), Recessed Can Light 1 (North-West), Recessed Can Light 2 (South-West), Wall Sconce Box (Entry Interior) | 15A Lighting Loop |
| Game_Room | Immediately inside the south entrance door jamb | Overhead Task Light Array (Center Rectangular Zone), Perimeter Accent Downlights | 15A Lighting Loop |
| Main_Kitchen | Main shared corridor partition wall, east of the Game Room entry | Island Pendant Lights (Fixtures over Island 'F1'), Under-Cabinet LED Strip Backing, General Kitchen Track Lighting Layout | 20A Dedicated Lighting/Control Loop |
| Owner_Bedroom | Left-hand wall immediately upon entry from the main living area | Ceiling Fan Light Kit (Center), Walk-In Closet Overhead Utility Light (Chained switch-leg) | 15A Arc-Fault Protected (AFCI) Circuit |
| Owner_Bathroom | Inside bathroom entrance, right-hand wall partition | Vanity Strip Mirror Light, Shower Exhaust Fan / Light Combo Box | 20A GFCI Protected Wet-Zone Circuit |
| Laundry_Room | Central utility hallway wall, adjacent to the linen closet | Overhead Flush-Mount Utility Light, Third Bathroom Ceiling Light (Interlinked service leg) | 15A Dedicated Utility Lighting |
| Second_Living_Room | Front Endwall entry door right-hand partition | Central Ceiling Fan Box, Recessed Pathway Can Lights (Chained along the eastern perimeter) | 15A Lighting Loop |
| Second_Kitchen | L-shaped counter return partition wall | Overhead Sink Downlight, Countertop Prep-Area Accent Lighting | 20A Appliance Space Lighting Circuit |
| Second_Bedroom | Inside bedroom entry door frame, left-hand side | Center Bedroom Light/Fan Kit, Closet Interior Utility Box | 15A AFCI Protected Circuit |
| Second_Bathroom | Far bottom-right entry partition wall | Overhead Mirror Vanity Box, Tub Ceiling Downlight | 20A GFCI Protected Circuit |
| Outside_Deck | Interior wall flanking the rear double doors (Main Kitchen exit) | Exterior Waterproof Wall Sconce 1 (Left Deck), Exterior Waterproof Wall Sconce 2 (Right Deck) | 15A Weather-Resistant Exterior Loop |
