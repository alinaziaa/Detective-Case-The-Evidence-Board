# Detective Case - The Evidence Board

## Project Overview

**Detective Case - The Evidence Board** is a single-player detective investigation game made with Python and Pygame Community Edition (pygame-ce). The player explores crime scenes, collects and studies evidence, interviews suspects, checks statements against clues, connects evidence on a board, reconstructs a timeline, and makes a final accusation.

The project contains ten cases. Cases unlock in order after the player correctly solves the previous case. Solved cases remain available to replay.

## Technology and Resources Used

- **Python 3.10 or newer** runs the game logic.
- **pygame-ce 2.5.0 or newer** provides the game window, drawing, mouse and keyboard input, fonts, sound, and frame updates. The dependency is listed in `requirements.txt`.
- **JSON files** hold the case content and saved game state.
- **Local image and audio assets** are stored in the project's `assests/` directory. They include backgrounds, clue images, suspect portraits, button images, and sound effects.
- **Pygame drawing and fonts** provide the interface, evidence icons, fallback suspect portraits, vector-style scenes, cards, and buttons.

The game runs locally. Its cases and saves do not require a web service, online account, database server, or network connection.

## Gameplay

Each case asks the player to identify who is responsible and explain how the evidence supports that conclusion.

1. Search the scene and collect clues.
2. Read the clue descriptions and analysis.
3. Interview suspects by choosing questions.
4. Present collected evidence to challenge a suspect's statement when it contradicts that statement.
5. Connect clues and people on the evidence board.
6. Put the case events in chronological order on the timeline.
7. Review the case summary, choose a suspect, and confirm the accusation.

Level 1 uses a draggable search tool to locate evidence. Levels 2-10 use clickable evidence markers. Level 3 includes two investigation locations: the classroom and library. A hint identifies an area to search and costs five points.

## The Ten Cases

| Level | Case | Investigation |
|---|---|---|
| 1 | **The Missing Necklace** | Investigate a diamond necklace stolen from a locked mansion bedroom. |
| 2 | **Murder in Room 302** | Examine a businessman's death that may have been disguised as natural. |
| 3 | **The Disappearing Student** | Search for Ahmed and reconstruct his last day across the classroom and library. |
| 4 | **The Observatory Cipher** | Trace the theft of a brass star chart through access records and workshop evidence. |
| 5 | **The Glasshouse Orchid** | Investigate the disappearance of a rare orchid from a university greenhouse. |
| 6 | **The Last Transmission** | Find a missing recording from a radio station archive and rebuild the night's events. |
| 7 | **The Clocktower Chime** | Investigate a missing bronze chime and a clock that stopped at the time of the theft. |
| 8 | **The Moonstone Gallery** | Solve the disappearance of a moonstone during a museum opening. |
| 9 | **The Harbor Lens** | Follow freight records and other evidence related to a missing lighthouse lens. |
| 10 | **The Velvet Mask** | Investigate a silver mask stolen from a theatre prop room after rehearsal. |

Each case is data-driven and includes six clues, suspects, interview questions, contradiction rules, evidence connections, a timeline, a solution, and a scene. Level 3 has four suspects; the other cases have three. The number of questions and timeline events varies by case.

## Screens and Features

- **Main menu:** Start a new investigation, continue a saved game, read instructions, open settings, or exit.
- **Case selection:** View case descriptions and locked, available, or solved status. The selector displays six cases per page so all ten fit.
- **Investigation:** Explore the scene, collect clues, use hints, switch Level 3 locations, and navigate to other investigation tools.
- **Evidence inventory and analysis:** Review discovered clues, their descriptions, their importance, and what they may mean.
- **Suspect interviews:** Inspect suspect profiles, motives, and alibis; ask questions and present evidence.
- **Contradiction detection:** The game checks whether a selected clue contradicts the selected suspect's answer.
- **Evidence board:** Move clue and suspect cards, make supported links, and remove links involving a selected card with **Delete**.
- **Timeline:** Drag events into chronological order and check the result.
- **Final accusation:** Review evidence, interviews, connections, timeline status, and score before confirming a suspect. Correct answers reveal the solution and unlock the next case; incorrect answers can be retried.
- **Settings:** Adjust music and sound-effect volume and toggle fullscreen.

## Scoring and Progress

The scoring system awards or deducts points for investigation actions:

| Action | Points |
|---|---:|
| Collect a clue | +10 |
| Make a correct evidence connection | +15 |
| Find a contradiction | +20 |
| Complete a timeline | +25 |
| Correct accusation | +50 |
| Incorrect evidence connection | -5 |
| Incorrect accusation | -10 |
| Use a hint | -5 |

Correctly solving a case marks it complete and unlocks the next case. The completed case and progress are saved automatically when the correct accusation is confirmed. The **Save** button stores the current investigation, and **Continue Game** restores it from `savegame.json`. Saved information includes the current case, collected clues, interviewed suspects, challenged statements, board links and positions, timeline arrangement, score, case progress, location, and audio settings.

## Controls

- **Mouse click:** Select buttons, clues, suspects, questions, and evidence.
- **Mouse drag:** Search with the Level 1 scanner, move evidence-board cards, or reorder timeline events.
- **H:** Request a hint during an investigation.
- **Delete:** Remove evidence-board connections that involve the selected card.
- **Escape:** Return to the main menu; from the main menu, exit the game.
- **F11:** Toggle fullscreen.

The game window can also be resized. The interface scales to fit the window while preserving its 1280 by 720 design layout.

## Project Structure

| File or directory | Purpose |
|---|---|
| `main.py` | Initializes Pygame, holds game state, manages screens and case progression, handles window events, and runs the main loop. |
| `config.py` | Defines the project paths, window size, frame rate, title, and shared colour palette. |
| `cases.json` | Contains the original cases (Levels 1-3). |
| `additional_cases.json` | Contains the added cases (Levels 4-10). |
| `requirements.txt` | Lists the Python package dependency, pygame-ce. |
| `savegame.json` | Stores local saved game progress. |
| `screens/` | Contains the menu, instructions, case selection, investigation, interview, analysis, inventory, evidence board, timeline, result, and settings screens. |
| `systems/` | Contains case loading, save handling, scoring, evidence-link checks, contradiction detection, timeline validation, and reusable UI components. |
| `assests/` | Contains local backgrounds, clue and suspect images, button images, and audio files. The existing folder name is intentionally retained. |

Case content is separated from screen code. `systems/case_manager.py` loads both case JSON files and combines their cases. Screen classes display and handle interactions, while the shared systems validate investigation actions and update game state.

## Running the Game on Windows

Open PowerShell or the VS Code terminal in the project folder:

```powershell
cd "C:\Users\Alina Zia\Downloads\Detective Game\Detective Game"
```

If dependencies are not installed, install them with:

```powershell
py -m pip install -r requirements.txt
```

Run the game using the project's virtual environment:

```powershell
.\.venv\Scripts\python.exe main.py
```

If the virtual environment is not available, run `py main.py` after installing the requirements.

## Validation

The ten-case campaign was checked to confirm that correct accusations unlock and advance to the next level in order, the final case has no extra level, and saved progress selects the next available case on the correct selector page.
