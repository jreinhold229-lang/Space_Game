# Vesper Drift | Campaign and orbital battles

Extract the entire ZIP. Open **play.py** in IDLE and press **F5**, or run `python play.py` from the extracted folder. Use Python 3.10+ with Tkinter. No pip packages are required. Closing the main window discards the session.

## Planet map

The campaign uses the 40 planets and 55 two-way routes in Vesper_Drift_55.json. Click a planet to inspect its economy, local fleets and direct routes. Gold marks the selection. Teal lines show destinations the chosen fleet can reach in one jump.

1. Choose **F1**, click **Kora**, then click **Jump F1 to KORA**. Select **F2** and queue the same trip to send reinforcements.
2. **Preview** shows planned positions and flags battles without firing. **Undo last** removes the latest order. Double-click a pending order to cancel it.
3. **End turn** moves the fleets. A peaceful trip such as Aster to Argo stays on the planet map. At Kora, Raider fleet R1 triggers a separate battle. No campaign attack order is needed.
4. After combat, inspect survivors with **Intel**. **Industry** makes ammunition, structural steel and new ships. Return to Aster to repair hulls or deploy manufactured ships. Shields recover on turns spent outside combat.

The **Army** tab moves troops along routes. Ground units do not trigger fleet combat. Planet economies are descriptive, and winning an orbital battle clears hostile ships without transferring ownership. The raiders defend Kora and Lyra. The campaign command box supports `idea` and `submit` for external planning.

## Orbital battle

Each fleet occupies one of 37 hexes. Ships inside each fleet retain their own shields, armor, hull and weapons. The strategic turn pauses until all engagements finish. If you prefer automatic combat, click **AI round** repeatedly until a result appears.

- Select a teal fleet, then click a highlighted adjacent hex to move once. Movement is optional. Order each fleet separately.
- Select a red fleet within two hexes. Choose **Guns**, **Salvo** or **Torpedo**. **Guard** halves incoming damage instead of firing. A fleet cannot move after receiving a fire or guard order.
- **Resolve round** moves the raiders toward the closest friendly fleet and resolves fire simultaneously. Unordered friendly fleets hold fire. **AI round** fills in missing moves and orders. The log records shots and losses.
- **Withdraw** returns surviving fleets to their departure planets. Unfired ammunition is refunded. A battle still unresolved after 30 rounds ends in withdrawal.
- Click **Close after battle** to proceed to the next battle or return to the planet map. Damage, losses and ammunition use carry over. The campaign clock advances once all battles finish.

## Code guide

| File | Responsibility |
|---|---|
| play.py | Starts the Tkinter application |
| space_game/planets.py | Reads planet positions and routes, draws circular planets and handles selection |
| space_game/gui.py | Main campaign controls and launch of each battle |
| space_game/encounter.py | Contact detection, range, tactical movement, rounds and withdrawal |
| space_game/battle_gui.py | Separate Tkinter Toplevel with hex drawing and click handling |
| space_game/combat.py | Shared ship ratings, ammunition, targeting and simultaneous damage |
| space_game/orders.py | Queue validation, projected movement and campaign timing |

Run `python -m unittest -v` to test. The live GUI test requires a desktop display.

---

# Legacy console reference

The following section applies only to the original four-system console started with `python -m space_game`. It retains its own manual attack and turn rules. Use **play.py** for the planet map and automatic encounters.

## Fleet combat

Your two fleets start at SOL. Raiders hold MARS and CERES. Try clearing both systems while preserving your destroyer. This is a sandbox, so play continues after victory or defeat. All fleets are visible. Ground forces operate independently.

```text
fleets
plan jump F1 to Mars and jump F2 to Mars
preview
end
suggest
attack F1 R1 torpedo
guard F2
preview
end
fleets
auto
preview
end
history
```

The raiders shoot on arrival. They focus on the weakest local fleet by combined hull and shields, breaking ties by ID. Guarding F2 halves the incoming damage but leaves F1 to attack alone. Try sending F2 back to SOL on the following turn for repairs. Jumping away happens before fire.

| Command | Effect |
|---|---|
| `fleets` | Show queued positions and surviving ships in screening order. H means hull and S means shields. |
| `jump F1 MARS` | Move one link. SOL connects to LUNA and MARS. MARS also connects to CERES. Each craft without a hyperdrive needs one hangar in its fleet. |
| `attack F1 R1 guns` | Fire all guns at a local enemy. Guns are free and the default. |
| `attack F1 R1 salvo` | Add one missile per launcher. Each point of enemy defense intercepts one per salvo. Each surviving missile adds 4 damage. |
| `attack F1 R1 torpedo` | Add one torpedo per two launchers, rounded up. Each bypasses missile defense and adds 9 damage against a lead ship with at least 36 maximum hull, otherwise 3. |
| `guard F2` | Halve total incoming fire, rounding down. |
| `produce steel 2`, then `repair F2` | At SOL, restore all surviving hulls for one steel per 10 missing hull across the fleet, rounded up. |
| `produce corvette 1`, then `deploy F1 corvette` | Consume one stocked ship at SOL. Deploy before other actions. Empty fleet IDs return to the yard for reuse. |
| `history` | Read battle reports from this session. |

One jump, attack, guard or repair per fleet per turn. Deployment is free of that limit. Idle fleets hold fire. Each side starts with 12 missiles and 4 torpedoes in shared stores. Replenish with production. A full salvo is required. Use guns if short.

Both sides fire simultaneously after movement. Combine damage per target, apply guard, then hit each ship in list order. Shields absorb first, then armor subtracts its rating once, then hull takes damage. Excess passes to the next ship. Destroyed ships are permanent losses. Untargeted ships regenerate a quarter of maximum shields, rounded up. Hull damage persists.

### Commanding with AI

`suggest` prints proposed attacks. `auto` queues them for uncommitted fleets. Both use the same local commander as the raiders. It chooses the highest immediate damage it can afford in fleet ID order, preferring guns on ties. It does not move, build or repair. You can issue manual orders first, then delegate the rest. Use `queue`, `cancel NUMBER`, `clear` or `preview` before `end`.

For external planners use `idea destroy R1 but protect F2` after arriving at MARS. The prompt includes fleet stats, positions, available jumps, commitments and projected supplies. Example reply entered at the console:

```text
submit [{"action":"attack","fleet":"F1","target":"R1","tactic":"torpedo"},{"action":"guard","fleet":"F2"}]
```

In Python, use `orders.plan` for projected positions, reservations and commitments, `orders.forecast(game, actor)` for the complete battle prediction and `orders.finish(game, actor)` to commit. This loop has one human-controlled side. The other side generates local attacks every turn. The older abstract functions in fleets.py are separate from this console.

### Ship ratings

| Ship | Hull | Shields | Armor | Guns | Launchers | Defense |
|---|---:|---:|---:|---:|---:|---:|
| fighter | 5 | 0 | 0 | 3 | 0 | 1 |
| bomber | 7 | 0 | 0 | 1 | 2 | 0 |
| gunship | 12 | 0 | 1 | 6 | 0 | 0 |
| landing_craft | 14 | 0 | 2 | 0 | 0 | 0 |
| boarding_ship | 18 | 0 | 3 | 0 | 0 | 0 |
| freighter | 24 | 0 | 0 | 0 | 0 | 0 |
| support_ship | 32 | 0 | 1 | 0 | 0 | 0 |
| corvette | 16 | 5 | 1 | 7 | 0 | 1 |
| frigate | 28 | 10 | 2 | 10 | 2 | 3 |
| destroyer | 36 | 15 | 2 | 14 | 6 | 1 |
| interdictor | 48 | 20 | 3 | 10 | 0 | 1 |
| cruiser | 64 | 25 | 4 | 30 | 4 | 2 |
| carrier | 80 | 35 | 3 | 14 | 0 | 4 |
| battleship | 120 | 50 | 7 | 68 | 8 | 3 |
| dreadnought | 180 | 80 | 10 | 110 | 12 | 5 |

## Play a turn

Run `python -m space_game` for the single-player console. Try these commands in order.

```text
stock
units
recipes truck
plan gather 20 ore and build 2 trucks and move A1 to Mars
queue
preview
end
stock
units
quit
```

The Federation starts with 40 of each raw material. Two trucks require 48 ore, so gathering 20 first leaves 12 ore. A1 moves all 100 troops from SOL to MARS. On the next turn it can reach CERES. This four-location scenario uses provisional routes and inventories. Quitting loses the session. Run `python -m space_game.demo` for the original scripted demonstration.

- Use `recipes` to list products. Queue individual orders with `gather ore 10`, `produce truck 1` or `move A1 LUNA`. Gathering shares a 40-unit allowance across resources each turn. Each unit can travel one direct route per turn.
- Production quantities mean additional units. The console spends existing parts first, builds missing parts automatically in whole batches and keeps extra output. Manufacturing has no time limit or labor cost. Vehicles and equipment stay in inventory.
- `queue` numbers orders. `cancel 2` removes the second if later orders still work. Otherwise cancel dependent orders first or use `clear`. `preview` shows projected stock. Only `end` applies the queue and advances the turn.
- `plan` accepts simple clauses joined by “and” or commas. Use build, make, produce, gather or mine followed by a number and item, or move/send UNIT to TARGET. Use exact recipe names for irregular plurals.

## AI orders

For broader goals, enter `idea equip a squad and send the largest available unit to Mars`. Copy the printed prompt into a model. It contains projected stock, recipes, gathering capacity and legal destinations for available friendly units. Paste the model's one-line array after `submit`. For example,

```text
submit [{"action":"produce","product":"infantry_equipment","quantity":1},{"action":"move","unit":"A1","target":"MARS"}]
```

This makes equipment and moves the unit separately. Equipping units is outside the simulation. No model service is connected. A Python integration can call `orders.planner_prompt(game, actor, idea)`, decode the model's reply with `json.loads`, and pass the list to `orders.enqueue(game, actor, proposals)`. Treat an empty reply array as no proposal. The caller controls the actor. Both interfaces validate the entire queue before accepting changes, with up to 100 orders and integer quantities from 1 through 1,000,000. Review with `preview` before committing.

## Source and scope

Function names, sample structures, blockade stages, the two-payment default threshold and coup weights came from prior design discussions. Implementations were rebuilt. Treat costs, thresholds, economic assumptions and combat balance as provisional.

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
