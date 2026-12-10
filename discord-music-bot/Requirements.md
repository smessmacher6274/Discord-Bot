# Purpose
This discord bot will manage all of the administrative tasks of the DM and party for a homebrew DND campaign. It will also manage music. Eventually it will evolve to be complex and handle almost everything within the realm of rolling, tracking, calculating, etc.

# High Level Requirements

## Requirements structure

This file contains the user-authored high-level intent. Original requirement text
is preserved below; stable IDs were added on 2026-11-15 for traceability.

- [Low-level requirements](docs/LOW_LEVEL_REQUIREMENTS.md) expand each of the 27 statements into numbered program requirements, current implementation, gaps, decisions and verification references.
- [High-level coverage gaps](docs/REQUIREMENTS_GAPS.md) records existing functionality without an explicit parent and command/rule differences. Suggested additions are not automatically approved.
- [Existing behavior contract and command inventory](docs/REQUIREMENTS.md) retains the earlier detailed requirements and test mapping as the implementation baseline.
- [Audit](docs/AUDIT.md) tracks defects; [checklist](docs/CHECKLIST.md) tracks offline/live verification.

Maintain the chain `HLR -> LLR -> source / tests / acceptance evidence`. Keep IDs
stable. Missing policy is a decision, not permission to invent a game rule.
Documentation here does not imply that future features are already implemented.


## Music

### HLR-MUS-01

The system will connect to Spotify and remember the connection.

### HLR-MUS-02

The system's play command (/play no input) will be able to fetch playlists and radios from spotify and convert them into youtube fetchable lists.

### HLR-MUS-03

The systemm will use the list and fetch playable songs. systemm will avoid music videos and will t will try different links if the previous keeps failing.

### HLR-MUS-04

The system's music commands will include a pause (/pause no input), skip (/skip no input), rewind (/rewind no input), shuffle (/shuffle ni input), show queue (/queue no input), skip all (/skipall no input), remove individual queued item (/remove will have a number input option to select which item in the queue to remove).

## Tracking and Database

### HLR-DATA-01

The system shall intially use a drive sheets but later a database to store all information needed for the rolls bellow.

### HLR-DATA-02

The system shall track whos turn it is. When a turn timer runs out, halfway, and with 10 seconds left the system shall make a noise to alert the user.

### HLR-DATA-03

The system shall have a order indicator (/currentTurn) that shows who's current turn it is,and if the turn has started.

### HLR-DATA-04

The system will record relic loadouts of the party based on the existing relic pool.



## General

### HLR-GEN-01

The system will penalize late players.

### HLR-GEN-02

The System will account for status modifier such as "Rule of Cool", "Rule of Drool", advantage, disdvantage and more.



## Party

### HLR-PTY-01

The system will allow party members to have a sign in command where users pick a character and use those character's saved status (/signing character name input from a dropdown).

### HLR-PTY-02

The system will allow users to see ablities of any chosen party member. Once logged in, the user will pick an ability and will be able to read the ability's information. The system will default to players signed in characters, but can be changed when chosing whose abilities to view. (/abilities when signed in requires no input but there is an optional party member input from dropdown. If not signed in it is mandatory. Both have an optional show/hide input to chose if they should show the rest of the discord)

### HLR-PTY-03

The system will track each party members health, armor, and chakara. (/currentStats character input)

### HLR-PTY-04

The system will have a party info command will show who is logged in as what character as well as what their current health, armor, and chakara are. (/party)

### HLR-PTY-05

The system will allow the party to view party loadout Will show all party members logged in or not but will have an indicator for who is logged in and who is not (/relicLoadout no input)

### HLR-PTY-06

The system will allow players to read relic's information with a command (/relicInfo name input from dropdown).

### HLR-PTY-07

The system will allow users to be able to switch relics with others free in the relic pool (/relicSwitch with two mandatory options. First the unclaimed relic and second their relic they wish to substitute with).

### HLR-PTY-08

The system will allow logged in players to roll the skill checks of the character. The system shall display their modifiers to the user when rolling. Skill will be kept in a specific order.

### HLR-PTY-09

The system will allow logged in players to roll an ability (/ability name input from drop down), rolling 2d10 plus the modifier.

### HLR-PTY-10

The system will allow logged in players to roll skill checks (/skill name input from drop down).

### HLR-PTY-11

The system will allow players to roll any dice (/roll input number of dice and input dice faces).


## DM Rolls

### HLR-DM-01

The system shall allow the DM to have a start (/session start, no input) and a stop (/session end, no input) command that records when the session starts and ends.

### HLR-DM-02

The sytem shall allow the Dm to create enemies (/gruntCreate difficulty roll input, /bossCreate difficutly roll input) enemies giving them a difficulty modifier and possibly some damage rolls.

### HLR-DM-03

The system shall allow the DM to have fight (/fightPlaylist optional number input), bossfight (/bossPlaylist optional number input), exploration (/explorationPlaylist optional number input), sad/death (/sadPlaylist optional number input) commands that play shuffled specific playlists pre linked and will have an optional name enter which will find a match within the list and start there.

### HLR-DM-04

The systemm shall allow the DM to have an initiative (/initiative, no input) where it will roll for initiative for all the logged in party

### HLR-DM-05

The system shall allow the DM to have a start (/playerStart player name input from dropdown) and a stop (/playerStop,no input, pauses whatever is current).

### HLR-DM-06

The system shall allow the DM to have a turn timer roll for logged in playes.


