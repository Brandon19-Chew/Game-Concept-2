# Game-Concept-2

This project is a game-style inventory (bag) management system. Open inventory to check the items including sort and information.
It simulates a RPG inventory UI where players can store, view, sort, and manage items visually.

The system focuses on:

  - Clean UI/UX
  - Item rarity system
  - Drag-and-drop inventory management
  - Tooltips and dynamic visuals
    
---

# 🧱 Core Features

## 1️⃣ Inventory Grid System
Inventory consists of a fixed grid:
 - 8 columns × 4 rows = 32 slots
   
Each slot can hold one item or be empty.

Slots visually react to:
 - Hover
 - Drag
 - Drop
 - Selection

## 2️⃣ Rarity System

Items have rarity tiers, which control:

 - Sorting priority
 - Color themes
 - Background glow

Rarity Order (Best → Worst):

 - Legendary
 - Epic
 - Rare
 - Uncommon
 - Common

Each rarity has:

 - Border color
 - Slot background
 - Tooltip color

This makes high-value items instantly recognizable.

## 3️⃣ Inventory Window (Bag UI)

Custom Inventory Window
 - Uses Toplevel with custom title bar
 - Fully draggable window
 - Styled like a fantasy RPG panel
   
UI Components
 - Header: Inventory title + close button
 - Sub-header:
 - Item count (e.g. 12 / 32)
 - Total gold value
 - “Sort by Rarity” button
 - Grid Canvas: Item slots
 - Tooltip System

## 4️⃣ Drag & Drop Item Management

Players can:

 - Click an item to pick it up
 - Drag it to another slot
 - Release to swap items

Handled via:

 - Mouse press
 - Mouse motion
 - Mouse release
 - Slot index detection

This mimics real game inventory behavior.

## 5️⃣ Tooltip System

When hovering over an item:

A floating tooltip appears

   Shows:
     - Item name
     - Rarity
     - Description
     - Gold value
     
Tooltip auto-adjusts position to stay on screen

This improves usability and clarity.

## 6️⃣ Sorting System

The “Sort by Rarity” button:

 - Collects all items
 - Sorts them using rarity priority
 - Packs them from left → right, top → bottom
 - Leaves empty slots at the end

This allows quick inventory organization.

## 7️⃣ Stackable Items

 - Items like potions or gold coins can stack
 - Quantity is displayed on the slot
 - Total gold calculation includes stack quantity

## 8️⃣ Main Game Window Integration

The inventory is part of a larger game UI:

 - Background with animated stars
 - A bag icon 🎒
 - Inventory opens by:
 - Clicking the bag
 - Pressing B (keyboard)

The main window and inventory window sync data.

---

Demo video below


https://github.com/user-attachments/assets/e3beb242-a1a0-4522-aff8-53e62c460d61

---
