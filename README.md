# Space Game

A Python 3.10+ strategy simulation toolkit reconstructed from the available AI Strategy Game discussion excerpts. No external dependencies. Run from the repository root.

```sh
python -m space_game
python -m unittest -v
```

The demo extracts ore, produces steel, trades one unit, calculates supply under a blockade and prints the next turn's AI input. It runs one scripted scenario. There is no interactive campaign, graphical interface or live AI connection.

## Source and scope

No original source files were available. Function names, sample structures, blockade stages, the two-payment default threshold and coup weights came from prior design discussions. Implementations were rebuilt. Treat costs, thresholds, economic assumptions and combat balance as provisional.

- **resources.py** stores balances under players[id]["resources"][category][name]. Use string IDs for JSON saves. Transactions return False on shortages. Direct overdrafts raise ValueError.
- **inventory.py** preserves earlier flat lookup and typed inventory alternatives separately from the campaign format.
- **politics.py** models regional influence, concession rights, loyalty, loan defaults, hidden estimates and coups. Interest compounds each turn. Default creates a claim. The caller decides whether to enforce it.
- **fleets.py** supplies the simplified ship template and eight blockade stages. Movement, combat, logistics and invasion were originally proposed functions. These versions use illustrative rules. The caller supplies valid destinations, distances and targets, maintains blockades and pays repair costs.
- **state.py** advances loans, dependencies and unit loyalty. Other operations are explicit calls. AI validation checks the action and target against a caller-provided set. Apply game-specific legality checks before executing any response. Save JSON-compatible dictionaries only.

Design discussions about culture, government statistics, diplomacy and story themes remain design ideas. No working implementations were recovered for them.

## Production and supply chains

[PRODUCTION.md](PRODUCTION.md) lists 77 recipes built from 15 natural resources. Each row gives the direct inputs, batch yield and intended use. The [raw material totals](PRODUCTION.md#raw-material-totals) show what to gather when starting with empty stores.

| Production stage | What it adds |
|---|---|
| [Refining](PRODUCTION.md#refining-and-fabrication) | Wood becomes lumber. Ore becomes iron, then steel with coal. Oil supplies both plastic and fuel. |
| [Components](PRODUCTION.md#factory-components) | Wire, motors, batteries, electronics, armor plates and machinery supply multiple industries. |
| [Infantry](PRODUCTION.md#infantry-and-field-supplies) | Ten rifles, uniforms, armor and ammunition packs plus one radio and one medical kit equip a squad of ten. |
| [Ground vehicles](PRODUCTION.md#motor-vehicles-and-ground-forces) | Build trucks and tracked vehicles or convert a utility vehicle into an ambulance or armored car. |
| [Ship modules](PRODUCTION.md#shipyard-modules-and-ordnance) | Build hull sections, drives, reactors, weapons, shields and cargo bays separately. |
| [Spaceships](PRODUCTION.md#spaceships) | Assemble all 15 fleet classes. Carriers need a separately produced air wing. |

The scripted demo still uses a simplified ore-to-steel conversion. To use the detailed recipes, call [production.py](space_game/production.py) explicitly.

```python
from space_game import production, resources

players = {"FED": resources.new_player("Federation")}
players["FED"]["resources"]["natural"].update(ore=8, coal=2)
production.produce(players, "FED", "iron", batches=2)  # 4 iron
production.produce(players, "FED", "steel", batches=2)  # 4 steel
print(production.raw_cost("truck", units=2))  # Estimate only
```

Each production call spends the listed inputs and adds the output to industrial stock. Missing inputs return False and leave all balances unchanged. Build or buy intermediate goods first. Production does not advance turns or deploy units. Quantities are starting values for playtesting.

Edit GROUPS in dependency order and run `python -m space_game.production` from the repository root to refresh the tables. Run `python -m unittest -v` to verify every recipe against its raw material totals.
