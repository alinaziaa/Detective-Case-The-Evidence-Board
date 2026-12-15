# 🕵️ Detective Case – The Evidence Board

**An Interactive Detective Investigation Game | Python & Pygame CE**

## 📌 Project Overview

Detective Case – The Evidence Board is a single-player detective investigation game developed using Python and Pygame Community Edition (pygame-ce).

The game challenges players to solve mysteries by exploring crime scenes, collecting evidence, interviewing suspects, identifying contradictions, connecting clues, reconstructing timelines, and making final accusations.

It features **10 unique detective cases**, each offering an engaging investigation experience with different mysteries, suspects, clues, and solutions.

## ✨ Key Features

- 🔎 **Crime Scene Investigation:** Explore scenes and discover hidden clues.
- 🧩 **Evidence Analysis:** Examine clues and understand their importance.
- 🗣️ **Suspect Interviews:** Question suspects and investigate their statements.
- ⚖️ **Contradiction Detection:** Challenge suspicious statements using relevant evidence.
- 📌 **Interactive Evidence Board:** Connect clues and suspects to build relationships.
- 🕒 **Timeline Reconstruction:** Arrange events in chronological order.
- 🎯 **Final Accusation:** Identify the responsible suspect based on collected evidence.
- 💾 **Save & Continue:** Save investigation progress and continue later.
- 🏆 **Scoring System:** Earn or lose points based on investigation decisions.
- 🔓 **Progressive Case Unlocking:** Unlock new cases by solving previous mysteries.
- 🔊 **Audio Settings:** Adjust music and sound-effect volume.
- 🖥️ **Fullscreen Support:** Enjoy a scalable game interface.

## 🕵️ The 10 Detective Cases

1. The Missing Necklace
2. Murder in Room 302
3. The Disappearing Student
4. The Observatory Cipher
5. The Glasshouse Orchid
6. The Last Transmission
7. The Clocktower Chime
8. The Moonstone Gallery
9. The Harbor Lens
10. The Velvet Mask

Each case includes clues, suspects, interviews, evidence connections, timeline events, and a final solution.

## 🎮 Gameplay Process

1. Select an available detective case.
2. Investigate the crime scene.
3. Collect and analyze clues.
4. Interview suspects and examine their statements.
5. Present evidence to identify contradictions.
6. Connect related evidence on the investigation board.
7. Reconstruct the sequence of events using the timeline.
8. Review the investigation summary.
9. Make the final accusation and solve the mystery.

## 🏆 Scoring System

| Investigation Action | Points |
|---|---:|
| Collect a clue | +10 |
| Correct evidence connection | +15 |
| Find a contradiction | +20 |
| Complete timeline | +25 |
| Correct accusation | +50 |
| Incorrect evidence connection | -5 |
| Incorrect accusation | -10 |
| Use a hint | -5 |

## 🛠️ Technologies Used

- **Python 3.10+** – Game logic and programming.
- **Pygame Community Edition** – Game development, graphics, input handling, and audio.
- **JSON** – Case information and saved game data.
- **Local Assets** – Backgrounds, clue images, suspect portraits, buttons, and sound effects.

## 📂 Project Structure

```text
Detective-Case-The-Evidence-Board/
│
├── main.py
├── config.py
├── cases.json
├── additional_cases.json
├── requirements.txt
├── savegame.json
│
├── screens/
│   ├── Main Menu
│   ├── Case Selection
│   ├── Investigation
│   ├── Interviews
│   ├── Evidence Board
│   ├── Timeline
│   └── Settings
│
├── systems/
│   ├── Case Manager
│   ├── Save Handler
│   ├── Scoring System
│   └── Evidence Validation
│
└── assests/
    ├── Backgrounds
    ├── Clue Images
    ├── Suspect Images
    └── Audio Files
```

## ⌨️ Game Controls

| Control | Action |
|---|---|
| Mouse Click | Select buttons, clues, suspects, and questions |
| Mouse Drag | Move evidence cards and timeline events |
| H | Request a hint |
| Delete | Remove selected evidence connections |
| Escape | Return to the main menu |
| F11 | Toggle fullscreen |

## 🚀 Installation & Setup

### Requirements

- Python 3.10 or newer
- Pygame Community Edition (pygame-ce)

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Folder

```bash
cd Detective-Case-The-Evidence-Board
```

### Step 3: Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### Step 4: Run the Game

```bash
py main.py
```

## 💾 Save System

The game automatically saves completed case progress and supports manual saving through the Save button.

The `savegame.json` file stores investigation progress, including collected clues, interviewed suspects, evidence connections, timeline arrangement, score, and settings.

## 🌟 Project Highlights

- 10 data-driven detective investigations.
- Interactive evidence collection and analysis.
- Logic-based suspect contradiction checking.
- Evidence relationship building.
- Timeline-based mystery reconstruction.
- Local game progress persistence.
- No online account or web service required.

## 👩‍💻 Developer

**Alina Zia**



⭐ If you enjoyed this detective investigation game, consider giving the repository a star!

**Developed with Python & Pygame Community Edition.**
