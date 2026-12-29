# Data summary

Made by `src/prepare_data.py`. Photos are not in Git.

- Classes: 102 (101 Food-101 dishes + not_food)
- Photos: 81275 (train 50805, val 5130, test 25340)
- Food-101 per dish: train 495-500, val 49-50, test 250-250
- not_food: train 419, val 90, test 90 from 30 Places365 scene types
- Broken files skipped: 0
- Duplicates dropped (exact / near, Hamming <= 3): val 0/10, train 3/112, exact copies within a split 3

Per-class counts: `reports/data_counts.csv`.

## not_food by place (scene type)

| place | train | val | test |
|---|---|---|---|
| places365/alley | 14 | 3 | 3 |
| places365/apartment_building/outdoor | 14 | 3 | 3 |
| places365/bathroom | 14 | 3 | 3 |
| places365/bedroom | 14 | 3 | 3 |
| places365/bookstore | 14 | 3 | 3 |
| places365/building_facade | 14 | 3 | 3 |
| places365/classroom | 14 | 3 | 3 |
| places365/clothing_store | 14 | 3 | 3 |
| places365/computer_room | 14 | 3 | 3 |
| places365/conference_room | 14 | 3 | 3 |
| places365/corridor | 14 | 3 | 3 |
| places365/crosswalk | 14 | 3 | 3 |
| places365/downtown | 14 | 3 | 3 |
| places365/hardware_store | 14 | 3 | 3 |
| places365/home_office | 14 | 3 | 3 |
| places365/hotel_room | 14 | 3 | 3 |
| places365/jewelry_shop | 14 | 3 | 3 |
| places365/living_room | 14 | 3 | 3 |
| places365/lobby | 14 | 3 | 3 |
| places365/office | 14 | 3 | 3 |
| places365/office_building | 14 | 3 | 3 |
| places365/office_cubicles | 14 | 3 | 3 |
| places365/parking_lot | 14 | 3 | 3 |
| places365/pharmacy | 14 | 3 | 3 |
| places365/residential_neighborhood | 14 | 3 | 3 |
| places365/shoe_shop | 14 | 3 | 3 |
| places365/shopfront | 14 | 3 | 3 |
| places365/staircase | 14 | 3 | 3 |
| places365/street | 13 | 3 | 3 |
| places365/waiting_room | 14 | 3 | 3 |

