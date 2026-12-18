# Production tables

Each row is one factory batch. Pay all direct inputs together and receive the full yield. Names match the Python stockpile keys. Quantities are provisional game units.

**Natural stock** includes bauxite, chemicals, coal, copper_ore, fiber, grain, latex, lithium, oil, ore, rare_crystals, sand, stone, uranium, wood. Here ore means iron ore and chemicals are a gathered commodity. All outputs go into industrial stock.

Use the [raw material totals](#raw-material-totals) to plan extraction. Use the assembly tables below when buying parts or spending existing stock. Charging both costs would count the same materials twice.

## Worked order for one truck

Build 1 chassis, 2 motors, 2 batteries, 8 tires, 3 glass, 4 lumber and reserve 2 steel for final assembly. After assembly keep 2 tires, 2 glass and 2 lumber, plus unused upstream components. Two trucks ordered together need only three batches of tires.

Personnel, deployment, build time, upkeep and combat effects are outside these recipes. Stock ammunition and fuel separately unless listed in the recipe. Ship roles describe intended use. A completed ship remains inventory until assigned by game logic.

## Refining and fabrication

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `lumber` | 4 | 5 wood | Crates, stocks and construction |
| `iron` | 2 | 4 ore | Castings and steel feedstock |
| `steel` | 2 | 2 iron + 1 coal | Frames, armor and machinery |
| `copper` | 3 | 4 copper_ore | Conductors |
| `aluminum` | 2 | 3 bauxite + 1 coal | Light structures |
| `glass` | 3 | 4 sand | Optics and displays |
| `silicon` | 2 | 3 sand + 1 coal | Control circuits |
| `plastic` | 4 | 3 oil | Insulation and casings |
| `fuel` | 5 | 4 oil | Operating reserves |
| `rubber` | 3 | 4 latex | Tires and seals |
| `fabric` | 4 | 5 fiber | Clothing and webbing |
| `composite` | 3 | 3 fiber + 2 plastic | Light armor and airframes |
| `concrete` | 5 | 5 stone + 2 sand | Foundations |

## Factory components

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `wire` | 6 | 2 copper + 1 plastic | Power distribution |
| `electronics` | 4 | 2 silicon + 3 wire + 1 plastic | Controllers |
| `optics` | 2 | 2 glass + 1 electronics | Sights and sensors |
| `machine_parts` | 4 | 2 steel + 1 iron | Gears and fittings |
| `motor` | 2 | 2 machine_parts + 3 wire + 1 steel | Electric drives |
| `battery` | 2 | 2 lithium + 1 wire + 1 plastic | Stored power |
| `armor_plate` | 3 | 4 steel + 1 composite | Heavy protection |
| `tools` | 3 | 1 steel + 1 lumber | Field and workshop tools |
| `construction_kit` | 1 | 5 concrete + 2 steel + 3 lumber + 1 tools | Outpost construction |
| `industrial_machinery` | 1 | 5 steel + 4 machine_parts + 2 motor + 2 electronics | Factory expansion |
| `spare_parts` | 5 | 3 machine_parts + 2 wire + 1 rubber | Maintenance stores |

## Infantry and field supplies

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `rifle` | 10 | 3 steel + 2 machine_parts + 2 lumber | Standard infantry guns |
| `machine_gun` | 2 | 3 steel + 3 machine_parts + 1 plastic | Squad support or vehicle mount |
| `heavy_gun` | 1 | 6 steel + 4 machine_parts + 1 optics + 1 motor | Artillery or tank armament |
| `ammunition` | 10 | 2 copper + 2 iron + 1 chemicals | Small arms supply packs |
| `shells` | 5 | 2 steel + 2 chemicals | Heavy gun supply packs |
| `uniform` | 10 | 5 fabric + 1 rubber | Field clothing |
| `body_armor` | 10 | 4 composite + 2 fabric | Personal protection |
| `radio` | 5 | 2 electronics + 1 battery + 1 plastic | Squad communications |
| `medical_kit` | 5 | 2 chemicals + 1 fabric + 1 plastic | Field treatment |
| `rations` | 10 | 4 grain + 1 plastic | Food packs |
| `infantry_equipment` | 1 | 10 rifle + 10 uniform + 10 body_armor + 10 ammunition + 1 radio + 1 medical_kit | One ten-person squad, including initial ammunition |
| `support_equipment` | 1 | 2 machine_gun + 5 ammunition + 2 tools + 1 radio | Optional squad upgrade |
| `power_armor` | 1 | 2 armor_plate + 3 motor + 2 battery + 2 electronics + 1 fabric | One powered suit |

## Motor vehicles and ground forces

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `tires` | 4 | 2 rubber + 1 steel | Four individual tires |
| `chassis` | 1 | 4 steel + 2 machine_parts | Wheeled vehicle frame |
| `tracks` | 1 | 5 steel + 3 machine_parts + 1 rubber | One pair of tracks |
| `motor_vehicle` | 1 | 1 chassis + 1 motor + 1 battery + 4 tires + 1 glass + 1 electronics | Light utility vehicle |
| `truck` | 1 | 1 chassis + 2 motor + 2 battery + 6 tires + 1 glass + 2 lumber + 2 steel | Cargo or troop transport |
| `ambulance` | 1 | 1 motor_vehicle + 5 medical_kit + 1 radio + 2 fabric | Conversion consumes the base vehicle |
| `armored_car` | 1 | 1 motor_vehicle + 3 armor_plate + 1 machine_gun + 1 radio | Wheeled reconnaissance |
| `apc` | 1 | 1 tracks + 6 armor_plate + 3 motor + 3 battery + 1 machine_gun + 1 radio | Tracked squad transport |
| `tank` | 1 | 1 tracks + 10 armor_plate + 4 motor + 4 battery + 1 heavy_gun + 1 machine_gun + 3 electronics + 1 radio | Heavy assault |
| `field_artillery` | 1 | 1 heavy_gun + 2 tires + 2 machine_parts + 2 steel | Towed gun |

## Shipyard modules and ordnance

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `airframe` | 1 | 4 aluminum + 3 composite + 1 glass | Small craft structure |
| `hull` | 1 | 10 steel + 4 aluminum + 2 armor_plate | One large ship section |
| `thruster` | 1 | 2 motor + 3 aluminum + 2 electronics | Local propulsion |
| `reactor` | 1 | 6 steel + 2 uranium + 4 electronics + 6 wire | Ship power |
| `hyperdrive` | 1 | 3 rare_crystals + 5 machine_parts + 6 electronics + 4 wire | Independent interstellar travel |
| `shield` | 1 | 2 rare_crystals + 3 electronics + 4 wire | Defensive generator |
| `avionics` | 1 | 2 optics + 3 electronics + 1 radio | Navigation and targeting |
| `life_support` | 1 | 1 motor + 3 plastic + 2 electronics + 2 rubber | Crew accommodation |
| `cargo_bay` | 1 | 4 steel + 4 lumber + 1 motor | Freight handling |
| `hangar` | 1 | 1 hull + 1 industrial_machinery + 3 electronics | Embarked craft facilities |
| `naval_gun` | 1 | 2 heavy_gun + 2 electronics + 4 steel | Ship battery |
| `launcher` | 1 | 3 steel + 2 electronics + 2 machine_parts | Ordnance rack |
| `missile` | 4 | 2 aluminum + 2 electronics + 2 fuel + 1 chemicals | Expendable ordnance |
| `torpedo` | 2 | 3 steel + 2 electronics + 3 fuel + 2 chemicals | Heavy expendable ordnance |
| `interdiction_array` | 1 | 6 rare_crystals + 8 electronics + 6 wire | Disrupts interstellar travel |

## Spaceships

| Output | Yield | Direct inputs | Use |
|---|---:|---|---|
| `fighter` | 1 | 1 airframe + 1 thruster + 2 battery + 1 avionics + 2 machine_gun | Local escort |
| `bomber` | 1 | 2 airframe + 2 thruster + 3 battery + 1 avionics + 2 launcher | Strike craft |
| `gunship` | 1 | 2 airframe + 2 thruster + 1 reactor + 1 avionics + 2 heavy_gun + 2 armor_plate | Close support |
| `landing_craft` | 1 | 3 airframe + 2 thruster + 1 reactor + 1 avionics + 1 cargo_bay + 3 armor_plate | Surface deployment |
| `boarding_ship` | 1 | 1 hull + 3 thruster + 1 reactor + 1 avionics + 1 life_support + 4 armor_plate + 3 tools | Local boarding operations |
| `freighter` | 1 | 3 hull + 2 thruster + 1 reactor + 1 avionics + 1 life_support + 1 hyperdrive + 6 cargo_bay | Bulk transport |
| `support_ship` | 1 | 4 hull + 3 thruster + 2 reactor + 1 avionics + 2 life_support + 1 hyperdrive + 3 cargo_bay + 2 industrial_machinery | Mobile workshop |
| `corvette` | 1 | 2 hull + 3 thruster + 1 reactor + 1 avionics + 1 life_support + 1 hyperdrive + 1 shield + 1 naval_gun | Patrol |
| `frigate` | 1 | 4 hull + 4 thruster + 2 reactor + 2 avionics + 1 life_support + 1 hyperdrive + 2 shield + 2 naval_gun + 2 launcher | Convoy escort |
| `destroyer` | 1 | 6 hull + 6 thruster + 3 reactor + 2 avionics + 2 life_support + 1 hyperdrive + 3 shield + 3 naval_gun + 6 launcher | Missile warfare |
| `cruiser` | 1 | 10 hull + 7 thruster + 4 reactor + 3 avionics + 3 life_support + 2 hyperdrive + 5 shield + 7 naval_gun + 4 launcher | Independent operations |
| `interdictor` | 1 | 8 hull + 5 thruster + 6 reactor + 4 avionics + 2 life_support + 2 hyperdrive + 4 shield + 2 naval_gun + 2 interdiction_array | Blockade support |
| `carrier` | 1 | 14 hull + 8 thruster + 6 reactor + 5 avionics + 6 life_support + 3 hyperdrive + 7 shield + 3 naval_gun + 6 hangar | Build its air wing separately |
| `battleship` | 1 | 20 hull + 10 thruster + 8 reactor + 4 avionics + 5 life_support + 3 hyperdrive + 10 shield + 16 naval_gun + 8 launcher + 30 armor_plate | Line combat |
| `dreadnought` | 1 | 32 hull + 14 thruster + 12 reactor + 6 avionics + 8 life_support + 4 hyperdrive + 16 shield + 28 naval_gun + 12 launcher + 60 armor_plate + 2 hangar | Fleet flagship |

## Raw material totals

Each row starts with empty stores and makes one full output batch. Shared parts are pooled within the order before rounding. Separate orders may reuse surplus, so adding rows can overstate the cost.

### Refining and fabrication from scratch

| Batch | Natural inputs |
|---|---|
| 4 `lumber` | 5 wood |
| 2 `iron` | 4 ore |
| 2 `steel` | 1 coal + 4 ore |
| 3 `copper` | 4 copper_ore |
| 2 `aluminum` | 3 bauxite + 1 coal |
| 3 `glass` | 4 sand |
| 2 `silicon` | 1 coal + 3 sand |
| 4 `plastic` | 3 oil |
| 5 `fuel` | 4 oil |
| 3 `rubber` | 4 latex |
| 4 `fabric` | 5 fiber |
| 3 `composite` | 3 fiber + 3 oil |
| 5 `concrete` | 2 sand + 5 stone |

### Factory components from scratch

| Batch | Natural inputs |
|---|---|
| 6 `wire` | 4 copper_ore + 3 oil |
| 4 `electronics` | 1 coal + 4 copper_ore + 3 oil + 3 sand |
| 2 `optics` | 1 coal + 4 copper_ore + 3 oil + 7 sand |
| 4 `machine_parts` | 1 coal + 8 ore |
| 2 `motor` | 2 coal + 4 copper_ore + 3 oil + 12 ore |
| 2 `battery` | 4 copper_ore + 2 lithium + 3 oil |
| 3 `armor_plate` | 2 coal + 3 fiber + 3 oil + 8 ore |
| 3 `tools` | 1 coal + 4 ore + 5 wood |
| 1 `construction_kit` | 2 coal + 8 ore + 2 sand + 5 stone + 5 wood |
| 1 `industrial_machinery` | 6 coal + 4 copper_ore + 3 oil + 24 ore + 3 sand |
| 5 `spare_parts` | 1 coal + 4 copper_ore + 4 latex + 3 oil + 8 ore |

### Infantry and field supplies from scratch

| Batch | Natural inputs |
|---|---|
| 10 `rifle` | 3 coal + 16 ore + 5 wood |
| 2 `machine_gun` | 3 coal + 3 oil + 16 ore |
| 1 `heavy_gun` | 7 coal + 4 copper_ore + 3 oil + 28 ore + 7 sand |
| 10 `ammunition` | 1 chemicals + 4 copper_ore + 4 ore |
| 5 `shells` | 2 chemicals + 1 coal + 4 ore |
| 10 `uniform` | 10 fiber + 4 latex |
| 10 `body_armor` | 11 fiber + 3 oil |
| 5 `radio` | 1 coal + 4 copper_ore + 2 lithium + 3 oil + 3 sand |
| 5 `medical_kit` | 2 chemicals + 5 fiber + 3 oil |
| 10 `rations` | 4 grain + 3 oil |
| 1 `infantry_equipment` | 3 chemicals + 4 coal + 8 copper_ore + 16 fiber + 4 latex + 2 lithium + 9 oil + 20 ore + 3 sand + 5 wood |
| 1 `support_equipment` | 1 chemicals + 4 coal + 8 copper_ore + 2 lithium + 6 oil + 20 ore + 3 sand + 5 wood |
| 1 `power_armor` | 5 coal + 8 copper_ore + 8 fiber + 2 lithium + 6 oil + 20 ore + 3 sand |

### Motor vehicles and ground forces from scratch

| Batch | Natural inputs |
|---|---|
| 4 `tires` | 1 coal + 4 latex + 4 ore |
| 1 `chassis` | 3 coal + 16 ore |
| 1 `tracks` | 4 coal + 4 latex + 20 ore |
| 1 `motor_vehicle` | 5 coal + 8 copper_ore + 4 latex + 2 lithium + 3 oil + 20 ore + 7 sand |
| 1 `truck` | 6 coal + 4 copper_ore + 8 latex + 2 lithium + 3 oil + 28 ore + 4 sand + 5 wood |
| 1 `ambulance` | 2 chemicals + 5 coal + 8 copper_ore + 5 fiber + 4 latex + 2 lithium + 6 oil + 20 ore + 7 sand |
| 1 `armored_car` | 10 coal + 8 copper_ore + 3 fiber + 4 latex + 2 lithium + 6 oil + 40 ore + 7 sand |
| 1 `apc` | 13 coal + 8 copper_ore + 3 fiber + 4 latex + 4 lithium + 9 oil + 56 ore + 3 sand |
| 1 `tank` | 23 coal + 8 copper_ore + 6 fiber + 4 latex + 6 lithium + 12 oil + 92 ore + 10 sand |
| 1 `field_artillery` | 8 coal + 4 copper_ore + 4 latex + 3 oil + 32 ore + 7 sand |

### Shipyard modules and ordnance from scratch

| Batch | Natural inputs |
|---|---|
| 1 `airframe` | 6 bauxite + 2 coal + 3 fiber + 3 oil + 4 sand |
| 1 `hull` | 6 bauxite + 9 coal + 3 fiber + 3 oil + 28 ore |
| 1 `thruster` | 6 bauxite + 5 coal + 4 copper_ore + 3 oil + 12 ore + 3 sand |
| 1 `reactor` | 4 coal + 8 copper_ore + 3 oil + 12 ore + 3 sand + 2 uranium |
| 1 `hyperdrive` | 4 coal + 8 copper_ore + 3 oil + 12 ore + 3 rare_crystals + 6 sand |
| 1 `shield` | 1 coal + 8 copper_ore + 3 oil + 2 rare_crystals + 3 sand |
| 1 `avionics` | 2 coal + 8 copper_ore + 2 lithium + 6 oil + 10 sand |
| 1 `life_support` | 3 coal + 4 copper_ore + 4 latex + 6 oil + 12 ore + 3 sand |
| 1 `cargo_bay` | 4 coal + 4 copper_ore + 3 oil + 20 ore + 5 wood |
| 1 `hangar` | 6 bauxite + 16 coal + 8 copper_ore + 3 fiber + 6 oil + 52 ore + 6 sand |
| 1 `naval_gun` | 13 coal + 4 copper_ore + 3 oil + 56 ore + 7 sand |
| 1 `launcher` | 4 coal + 4 copper_ore + 3 oil + 16 ore + 3 sand |
| 4 `missile` | 3 bauxite + 1 chemicals + 2 coal + 4 copper_ore + 7 oil + 3 sand |
| 2 `torpedo` | 2 chemicals + 3 coal + 4 copper_ore + 7 oil + 8 ore + 3 sand |
| 1 `interdiction_array` | 2 coal + 8 copper_ore + 3 oil + 6 rare_crystals + 6 sand |

### Spaceships from scratch

| Batch | Natural inputs |
|---|---|
| 1 `fighter` | 12 bauxite + 10 coal + 8 copper_ore + 3 fiber + 4 lithium + 9 oil + 20 ore + 10 sand |
| 1 `bomber` | 21 bauxite + 17 coal + 12 copper_ore + 6 fiber + 4 lithium + 12 oil + 28 ore + 20 sand |
| 1 `gunship` | 21 bauxite + 28 coal + 16 copper_ore + 9 fiber + 2 lithium + 15 oil + 76 ore + 20 sand + 2 uranium |
| 1 `landing_craft` | 27 bauxite + 24 coal + 16 copper_ore + 12 fiber + 2 lithium + 15 oil + 48 ore + 20 sand + 2 uranium + 5 wood |
| 1 `boarding_ship` | 21 bauxite + 29 coal + 16 copper_ore + 3 fiber + 4 latex + 2 lithium + 15 oil + 72 ore + 19 sand + 2 uranium + 5 wood |
| 1 `freighter` | 27 bauxite + 57 coal + 24 copper_ore + 3 fiber + 4 latex + 2 lithium + 18 oil + 180 ore + 3 rare_crystals + 22 sand + 2 uranium + 30 wood |
| 1 `support_ship` | 39 bauxite + 77 coal + 32 copper_ore + 3 fiber + 8 latex + 2 lithium + 24 oil + 236 ore + 3 rare_crystals + 31 sand + 4 uranium + 15 wood |
| 1 `corvette` | 27 bauxite + 51 coal + 24 copper_ore + 3 fiber + 4 latex + 2 lithium + 18 oil + 148 ore + 5 rare_crystals + 32 sand + 2 uranium |
| 1 `frigate` | 42 bauxite + 92 coal + 40 copper_ore + 3 fiber + 4 latex + 2 lithium + 27 oil + 280 ore + 7 rare_crystals + 51 sand + 4 uranium |
| 1 `destroyer` | 63 bauxite + 141 coal + 56 copper_ore + 6 fiber + 8 latex + 2 lithium + 39 oil + 436 ore + 9 rare_crystals + 73 sand + 6 uranium |
| 1 `cruiser` | 93 bauxite + 231 coal + 84 copper_ore + 9 fiber + 8 latex + 2 lithium + 57 oil + 748 ore + 16 rare_crystals + 109 sand + 8 uranium |
| 1 `interdictor` | 72 bauxite + 151 coal + 80 copper_ore + 6 fiber + 8 latex + 2 lithium + 51 oil + 428 ore + 26 rare_crystals + 94 sand + 12 uranium |
| 1 `carrier` | 156 bauxite + 311 coal + 112 copper_ore + 15 fiber + 16 latex + 2 lithium + 84 oil + 936 ore + 23 rare_crystals + 138 sand + 12 uranium |
| 1 `battleship` | 165 bauxite + 485 coal + 152 copper_ore + 24 fiber + 16 latex + 2 lithium + 105 oil + 1640 ore + 29 rare_crystals + 200 sand + 16 uranium |
| 1 `dreadnought` | 267 bauxite + 823 coal + 240 copper_ore + 45 fiber + 24 latex + 2 lithium + 168 oil + 2812 ore + 44 rare_crystals + 326 sand + 24 uranium |
