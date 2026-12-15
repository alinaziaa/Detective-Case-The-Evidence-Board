# Detective Case - The Evidence Board

A complete Pygame investigation game for a university HCI project.

For the full feature, technology, gameplay, architecture, and run guide, see [GAME_DOCUMENTATION.md](GAME_DOCUMENTATION.md).

## Requirements

- Python 3.10 or newer
- pygame-ce

## Installation

```powershell
py -m pip install -r requirements.txt
```

## Run

From the project folder:

```powershell
py main.py
```

## Controls

- Drag the **SEARCH** box over a hidden evidence location and release to reveal it.
- Correct evidence locations turn the search box green; empty locations turn it red.
- Discovered evidence appears in the two-row inventory and can be clicked to review.
- Use the suspect screen to ask questions and present collected evidence.
- In the Evidence Board, drag cards, select two cards to connect them, and press `Delete` to remove connections involving a selected card.
- Drag timeline events vertically, then select **Check Order**.
- Review the evidence on the final accusation screen and confirm your choice.
- Use **Save** on the investigation screen to save progress.
- Use **Continue Game** on the main menu to restore progress.

## Gameplay

Ten cases are available: **Level 1 - The Missing Necklace**, **Level 2 - Murder in Room 302**, **Level 3 - The Disappearing Student**, **Level 4 - The Observatory Cipher**, **Level 5 - The Glasshouse Orchid**, **Level 6 - The Last Transmission**, **Level 7 - The Clocktower Chime**, **Level 8 - The Moonstone Gallery**, **Level 9 - The Harbor Lens**, and **Level 10 - The Velvet Mask**. Levels unlock in order: solve a case with a correct accusation to unlock the next one. Completed cases remain available to replay, and case completion is saved automatically. The additional cases are loaded from `additional_cases.json`. The project keeps its existing `assests/` folder name and reuses its supplied sound effects, portraits, and custom vector scenes.

Levels 2 through 10 use clickable evidence markers, clue analysis, interviews, evidence-board connections, a five-event timeline, and a final accusation. Level 3 adds two locations; Levels 4 through 10 each introduce a new case and illustrated scene. A correct Level 3 accusation awards 50 points and reveals Ahmed's story.

Unlocked and completed levels are saved automatically. Use **Save** to store the current investigation, score, collected evidence, board connections, timeline order, and current location; **Continue Game** restores that save. Resize the game window or press **F11** for fullscreen; the interface scales to fit.

Level 1's culprit is David, the security guard. His master key allowed access, his print was in the bedroom, CCTV and footprints placed him in the relevant corridor, and the outward-facing window damage was staged.
