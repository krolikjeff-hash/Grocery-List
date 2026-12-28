# Grocery List

A shared household shopping list: pick meals and their ingredients land in one list, sorted by aisle, live on
everyone's phone. Live at https://krolikjeff-hash.github.io/Grocery-List/

**This repo is public.** Keep names, email addresses and anything else private out of the code, docs and commit
messages. Private notes live in the owner's project folder, not here.

## How it works
- One file, `index.html`: inline CSS and vanilla JS, no build step. GitHub Pages serves `main`, so **a push to `main`
  is a deploy**, live in a minute or two.
- Data: one Firestore document, `shopping-list/main`, holding `selectedRecipes`, `customItems`, `removedKeys` and
  `checkedKeys`. The security rules are kept only in the Firebase console. The `apiKey` in the page is a normal public
  web key.
- Recipes are data inside `index.html`:
  - `RECIPES`: regular meals
  - `TO_TRY`: the "Recipes to Try" section
  - `HOLIDAYS`: one entry per holiday (Thanksgiving so far)
- Recipe shape: `{"name", "time", "recipeUrl", "ingredients": [{"ingredient", "qty", "category"}]}`. `category` must be
  one of `CATEGORY_ORDER`.
- `TO_TRY` and each holiday are drawn by `buildHolidayGroup()`.

## Common changes
- **Add a recipe:** new ones go in `TO_TRY`. Reuse existing ingredient names and categories ("Eggs", "Scallions / green
  onions"), because ingredients only merge on the list when both match exactly.
- **Promote a recipe:** only when the owner says so. Move its entry from `TO_TRY` to `RECIPES` and keep the name the same.
- **Test before pushing:** `python tests/test_app.py index.html`. It fakes Firebase, so it can't touch the real list.
  Setup is in the file's header.
- **Don't test by clicking on the live site.** Every tap changes the household's real list.

## Gotchas
- CSS exists twice: the `<style id="style-tag">` block and the `CSS_TEXT` string (a fallback). Change both.
- Recipe names are the IDs. They must be unique, and renaming one drops it from a list where it's picked.
- Every save rewrites the whole Firestore document, so two people tapping at the same moment can overwrite each other.
- `normalizeState()` drops fields it doesn't know, and "Start new list" resets the document. Any new shared data needs
  both handled. A phone still showing an old version of the page would also erase the new field on its next save, so a
  separate document is safer; that needs a rules change in the Firebase console.
- `sw.js` is a "kill switch" that removes another app's service worker once published here by mistake. The app doesn't
  use a service worker. Its own note says it can be deleted after a couple of weeks.

## Resume here
Open items, in order:
1. **Recipe cards in one place anyone can open.** Many `recipeUrl` links ask for a sign-in. The
   cards are moving to shared Dropbox links: try Spinach Egg Bites on a few phones first, then replace each `recipeUrl`.
2. **Spinach Egg Bites button:** already on its shared Dropbox link; waiting for the phone test. Links use the `&raw=1`
   ending, which opens the PDF itself instead of Dropbox's page.
3. **Idea, not requested:** a "Cooked it" tally with a Promote button after about three times. Read the
   `normalizeState()` gotcha first.
