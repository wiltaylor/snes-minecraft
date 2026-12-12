# Cairnlight field guide

[Back to the quick start and controls](../README.md)

The landing beach always faces east. Look for the compass letter beside the sun or moon. Press Select, then R twice to see the chart. The green plus is you. The white caret marks home. A gold star marks a dark beacon and turns turquoise when you light it.

## Get settled

**Build a shelter.** The first belt slot holds twelve boards. Tap X to get to soil, lamps, a tent, saplings and berries. To put something else there, press Select, move to the item, choose a slot with X and press A. Materials stay in the pack when you replace their belt shortcut.

Stand back a couple of blocks, look down with R and aim at a free face. Tap A to add a block to that face. Hold A to build a row while backing up. Use X and A together to add blocks directly against stations, gates and other usable surfaces. Hold Y to take a misplaced block back.

Pause your aim on a block to see its name. For a matching block, stand still, hold X and tap Y. This selects the material in your pack without disturbing the structure. Sand falls if you remove its support and sinks through water. Fire it in a kiln for clear sea glass windows.

| Matching a material | A window facing the cove |
| --- | --- |
| ![The gold outline and meadow prompt](images/inspect.png) | ![The eastern beacon seen through a pane of sea glass](images/window.png) |

**Grow food.** A on a berry bush gives two berries and lets the bush regrow. Y takes the whole bush for replanting. Equip berries and use A to recover up to two hearts or offer a berry to a sunfinch for glow salt. One berry also makes two seeds in Craft. Sow them on soil or meadow. Berries regrow in about 40 seconds of play. A cedar takes about a minute and needs a clear space six blocks high with room for a three-by-three crown. Up to 64 plants can grow at once.

**Prepare for dark.** A day and night together take about nine minutes. The clock stops in menus. Plant lamps to keep gloomwings away, fend them off with Y or rest at a tent to skip to dawn. Using a tent sets your home to where you are standing. Recall in the field kit spends one glow salt to return there.

## Explore further

- Mine cedar and cut it into boards. Save some needles for rope ladders and tents. Stand beside a ladder and hold B to climb.
- Select a lamp on your belt for light in the caves. A copper pick can break sun amber and basalt. An amber pick works three times as fast as flint.
- Craft a shell coat to reduce damage or wind boots for a second jump in midair. Upgrades take effect immediately and appear on the pause screen.
- Dive south of the landing and look for cargo under the waves. Glow shells yield salt, rose coral yields chalk and sea kale yields seeds. In Voyage you have about 15 seconds of air. Hold B to surface.
- Digging beneath water lets the water above refill that cell. Scoop a water block with sea glass to leave an air pocket. The tide does not spread sideways.

## Fit out a building

| Device | How it works |
| --- | --- |
| Workbench and kiln | Place near each other. Stand within three blocks horizontally and two vertically. Use A on either to open Craft. |
| Locker | Press A to deposit, Y to withdraw and X to toggle one item or a stack. Each stack holds 99. Empty a locker before mining it. Up to 64 lockers can hold items. |
| Lift gate | Leave three free blocks above the floor. A opens the door. Look up at the rail and press A to close it once the doorway is clear. |
| Spring pad | Stand on it and press B for a higher jump. Land on one to avoid fall damage. |
| Waystone | Install at least two. A travels to the next one in the loop. To move on from the top of a stone, aim at empty sky and press A. Leave headroom above the destination. |
| Sun dial | Press A to advance to the next of dawn, noon, sunset and midnight. |

## Build a circuit

Use a spring pad as a pressure switch and gilt tiles to carry the signal. A simple build needs a pad, four gilt tiles, a lamp and a lift gate. Try it in Free Build first.

1. Lay four gilt tiles in a two-by-two square. Hold X while pressing A to build against a tile.
2. Put a spring pad beside one corner of the square and a gate on the opposite side. Put a lamp on top of one of the gilt tiles.
3. Step onto the pad or press A on a gilt tile. The tiles change color, the gate opens and the lamp goes dark. Step off and back on to reverse the changes. You can also use A to switch a lamp by hand.

| Before the pulse | After the pulse |
| --- | --- |
| ![A spring pad wired to a lamp and a closed gate](images/circuit-closed.png) | ![The same circuit after it opens the gate and turns off the lamp](images/circuit-open.png) |

Tiles can branch, climb walls and form loops. Connect them face to face. A pulse visits up to 128 tiles and devices, with each device switching only once. Keep the doorway clear so a gate can close.

## Optional walkthrough

<details>
<summary>Show the locations and crafting route for a complete voyage</summary>

The route below is exercised by [the controller playthrough](../tests/voyage.py) on seed `5CA7`. Other islands keep the landing and beacon sites, with different terrain in between.

1. From the landing at **E32 S32**, walk east. Open the cargo box at **E36 S33** with A. Mine four blocks of sand along the beach. Turn back toward the landing.
2. Go to **E29 S30**. Follow the lit steps west into the cavern and open the box at **E23 S30**. Together these two boxes give four ore, six stone, four glow salt and four berries.
3. In the Supplies section of Craft, spend four boards on a **workbench** and five stone on a **kiln**. Crafting equips the new block, so place each one before making the next. Keep both close.
4. In Foundry, turn three ore into three copper. Combine the three copper with two boards for a **copper pick**. Fire the sand in two batches for four pieces of **sea glass**.
5. Look down in the chamber around **E24 S30**. Mine six **sun amber** from the floor. Make three **sun lenses** at your bench. Each uses one sea glass, two amber and one glow salt.
6. Spend your remaining glow salt on **Recall**, or climb the steps. Use A on the dark center of each beacon with a lens in your pack. The sites are **E42 S31**, **E13 S14** and **E21 S51**. Travel in any order.
7. Press A after the third beacon. Gloomwings disappear and double-tapping B unlocks flight for the rest of the voyage. The island stays editable.

</details>
