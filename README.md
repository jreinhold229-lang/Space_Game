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
