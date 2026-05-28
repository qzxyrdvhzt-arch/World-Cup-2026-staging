# world_cup_v1.html Stripping Checklist

**File:** `/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026/world_cup_v1.html`

**Goal:** Remove all 313 Club, Members, Playground, and game-specific code. Keep: design system, article architecture, nav patterns, scorebug logic.

**Approach:** Open the file in your editor (VS Code recommended). Use Find & Replace (Cmd+H) or manual search to locate and delete each section.

---

## Step 1: Update File Header & Metadata

### 1.1 File Comment (Line 2)
**Find:**
```
<!-- detroit_sports_v10.5.html — v10.5: 313 Crossword ...
```

**Replace with:**
```
<!-- world_cup_v1.html — v1.0: Forked from Detroit Sports v10.5, stripped for World Cup tournament coverage (groups, bracket, recaps). -->
```

### 1.2 Page Title (Line ~7)
**Find:**
```html
<title>Detroit Sports Network — Premier Coverage of Lions, Tigers, Pistons & Red Wings (v10.5)</title>
```

**Replace with:**
```html
<title>2026 FIFA World Cup — Live Coverage, Groups, Bracket & Analysis</title>
```

### 1.3 Meta Description (Line ~8)
**Find:**
```html
<meta name="description" content="Independent, in-depth coverage of Detroit's four major sports franchises. Reporting, analysis, and the stories behind the scores." />
```

**Replace with:**
```html
<meta name="description" content="Live coverage of the 2026 FIFA World Cup. Groups, bracket, match recaps, previews, and tournament analysis." />
```

---

## Step 2: Remove CSS for Games (Lines ~1440–2200)

### 2.1 Find & Delete Game CSS Sections

Use Find to search for these comments and **delete the entire CSS block** below each:

**Search 1:** `v10.1: Daily Trivia game styles`
- Delete from that comment through the closing `}` of the CSS block (~20–40 lines)

**Search 2:** `v10.2: Detroitle styles`
- Delete from that comment through the closing `}` (~50–100 lines)

**Search 3:** `v10.3: 21 Questions`
- Delete from that comment through the closing `}` (~100–150 lines)

**Search 4:** `v10.5: 313 Crossword styles`
- Delete from that comment through the closing `}` (~100–150 lines)

**Tip:** In VS Code, after finding a comment, you can:
1. Position cursor at the start of the comment
2. Use Cmd+Shift+K to delete lines (repeat as needed)
3. Or select the block and delete

---

## Step 3: Remove Members Hero Block (Homepage Teaser)

### 3.1 Find & Delete Members Teaser
**Search:** `Membership · The 313 Club` (on the homepage)
- This is the gold/dark hero block on the home page teaser
- Find the opening `<section class="members-hero">` or `<div class="members-hero">`
- Delete from `<section` or `<div` through the closing `</section>` or `</div>`
- **This section is ~100–150 lines** (includes "The 313 Club", "$3.13/mo", game cards, etc.)

**Telltale signs you're in the right block:**
- Contains "Membership · The 313 Club"
- Contains "$3.13 a month"
- Contains "Daily trivia", "Crossword", "Detroitle", "21 Questions"
- Includes buttons like `onclick="showMembers()"`

---

## Step 4: Remove Full Members Landing Page

### 4.1 Find & Delete Members View
**Search:** `id="view-members"`
- Find the `<section class="team-view" id="view-members">`
- **Delete the entire section** from opening `<section>` to closing `</section>`
- **This section is ~500–800 lines** (contains all 313 Club page content, stub book, game cards, etc.)

**Telltale signs of the end:**
- Look for the closing `</section>` that matches the opening `<section id="view-members">`
- The next visible section should be `id="view-articles"` or similar

---

## Step 5: Remove Game Functions & Data

### 5.1 Find & Delete Function: showMembers
**Search:** `function showMembers()`
- Delete the entire function (~20–30 lines)
- Ends with a closing `}`

### 5.2 Find & Delete Function: showDetroitle
**Search:** `function showDetroitle()`
- **This is a large function** (~500–1000 lines)
- Delete from `function showDetroitle() {` through the matching closing `}`
- **Be careful:** This function contains extensive game logic, state management, keyboard binding, etc.

### 5.3 Find & Delete Function: show21Q
**Search:** `function show21Q()`
- **This is a large function** (~700–1000 lines)
- Delete from `function show21Q() {` through the matching closing `}`

### 5.4 Find & Delete Function: showCrosswordReplay & showCrossword
**Search 1:** `function showCrosswordReplay()`
- Delete the entire function (~30–50 lines)

**Search 2:** `function showCrossword()`
- **This is a large function** (~300–500 lines)
- Delete from `function showCrossword() {` through the matching closing `}`

---

## Step 6: Remove Playground Module & Stub Ledger

### 6.1 Find & Delete Playground Module
**Search:** `window.Playground = (function`
- **This is a massive block** (~400–500 lines)
- Delete from `window.Playground = (function () {` through the matching `})();` at the very end
- This module contains: `dayIndex()`, `creditStubs()`, `getBalance()`, `hasPlayedToday()`, `timeUntilTomorrow()`, all localStorage persistence logic

**How to find the end:** Look for `});` followed by a blank line, then comments about the next game function (e.g., "// Reuses window.Playground")

### 6.2 Find & Delete Game Data Objects
**Search for these comments and delete the data blocks below them:**

**Search 1:** `TRIVIA_POOL` or `const triviaQuestions`
- Delete the entire question array

**Search 2:** `DETROITLE_POOL` or `const detroitleAthletes`
- Delete the entire athlete array (~500–1000 lines, includes 24 athletes with full details)

**Search 3:** `ATHLETE_MATRIX` or `const athleteMatrix`
- Delete the entire matrix

**Search 4:** `QUESTIONS_BANK` or `const questionsBank`
- Delete the entire questions array

**Search 5:** `CROSSWORD_POOL` or `const crosswordPool`
- Delete the entire crossword puzzle array (~400–600 lines, includes 5 puzzles)

---

## Step 7: Remove Navigation Links

### 7.1 Update Nav to Remove Members Link
**Search:** `Members` (in the nav/header area)
- Find the nav item or dropdown that says "Members"
- Delete the entire nav link (usually an `<a>` tag with `onclick="showMembers()"`)
- Keep: Teams, Articles, History (if present)

### 7.2 Remove Game Nav/References in Footer
**Search:** "Daily Trivia", "Detroitle", "21 Questions", "Crossword"
- If these appear in footer links or other nav areas, delete them
- They should no longer have entry points

---

## Step 8: Final QA Checks

After deleting all the above, do these searches to confirm nothing was missed:

**Search for lingering references:**
1. `showMembers` — should return 0 results
2. `showDetroitle` — should return 0 results
3. `show21Q` — should return 0 results
4. `showCrossword` — should return 0 results
5. `Playground` — should return 0 results (or only in comments explaining the deletion)
6. `313 Club` — should return 0 results
7. `Stubs` — should return 0 results
8. `triviaQuestions` — should return 0 results
9. `detroitleAthletes` — should return 0 results
10. `crosswordPool` — should return 0 results

If any of these return results, you've missed a section. Search for it and delete.

---

## Step 9: Update Homepage Hero

### 9.1 Update Hero Heading
**Search:** `Your home for Detroit sports`
- Replace with: `The 2026 World Cup`

### 9.2 Update Hero Subtitle (if present)
Replace Detroit-specific framing with World Cup framing. Example:
- Old: "Independent editorial coverage of Lions, Tigers, Pistons, and Red Wings"
- New: "Live coverage of 32 teams, 8 groups, and one champion"

---

## Checklist Template

Copy & paste, mark off as you go:

```
STEP 1: Update Header & Metadata
  [ ] 1.1 File comment
  [ ] 1.2 Page title
  [ ] 1.3 Meta description

STEP 2: Remove CSS for Games
  [ ] 2.1 Daily Trivia CSS
  [ ] 2.1 Detroitle CSS
  [ ] 2.1 21 Questions CSS
  [ ] 2.1 Crossword CSS

STEP 3: Remove Members Hero
  [ ] 3.1 Members teaser block

STEP 4: Remove Members Landing
  [ ] 4.1 Members view (#view-members)

STEP 5: Remove Game Functions
  [ ] 5.1 showMembers()
  [ ] 5.2 showDetroitle()
  [ ] 5.3 show21Q()
  [ ] 5.4 showCrosswordReplay() & showCrossword()

STEP 6: Remove Playground & Data
  [ ] 6.1 Playground module
  [ ] 6.2 Trivia data
  [ ] 6.2 Detroitle athletes
  [ ] 6.2 Athlete matrix
  [ ] 6.2 Questions bank
  [ ] 6.2 Crossword pool

STEP 7: Remove Nav Links
  [ ] 7.1 Members link
  [ ] 7.2 Game references

STEP 8: Final QA Searches
  [ ] All 10 searches return 0 results

STEP 9: Update Homepage Hero
  [ ] 9.1 Hero heading
  [ ] 9.2 Hero subtitle
```

---

## Pro Tips

1. **Use VS Code Find & Replace (Cmd+H)** — you can use regex if needed
2. **Collapse CSS blocks** — VS Code lets you collapse `{ }` blocks for easier navigation
3. **Undo frequently** — Cmd+Z if you delete the wrong thing
4. **Save as you go** — Save after every major deletion (Cmd+S)
5. **Line count** — File should shrink from ~6755 lines to ~4500–5000 lines after stripping (you're removing ~1500–2000 lines of game + members code)

---

**When Done:** Save the file. I'll test it by opening in a browser to confirm all links work and the site loads cleanly without errors.

**Timeline:** This should take ~30–45 minutes with a careful approach. Once done, we move to **Day 1 work: build the group stage tab.**

Ready?
