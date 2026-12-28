"""Smoke test for the shopping list app, with Firebase faked so the family's live list is never touched.

Setup (once):  pip install playwright   (it drives the Google Chrome already on the PC; no browser download)
Run:           python tests/test_app.py <path to index.html> [screenshot.png]
"""
import sys
from playwright.sync_api import sync_playwright

INDEX = sys.argv[1]
SHOT = sys.argv[2] if len(sys.argv) > 2 else None
URL = "http://local.test/"
JS = {"content_type": "text/javascript", "headers": {"Access-Control-Allow-Origin": "*"}}
APP = "export const initializeApp=()=>({});"
STORE = """export const initializeFirestore=()=>({}),persistentLocalCache=()=>({}),persistentMultipleTabManager=()=>({}),doc=()=>({});
export const setDoc=(r,s)=>{window.__written=s;return Promise.resolve()};
export const onSnapshot=(r,o,cb)=>cb({exists:()=>true,data:()=>({selectedRecipes:['Classic Lasagna']}),metadata:{}});"""


def route(r):
    u = r.request.url
    if u.startswith(URL):
        with open(INDEX, encoding="utf-8") as f:
            r.fulfill(body=f.read(), content_type="text/html; charset=utf-8")
    elif "firebase-app" in u:
        r.fulfill(body=APP, **JS)
    elif "firebase-firestore" in u:
        r.fulfill(body=STORE, **JS)
    else:
        r.abort()  # nothing else reaches the network


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", route)
    page.goto(URL)

    groups = page.locator(".holiday-toggle")
    for i in range(groups.count()):
        groups.nth(i).click()  # open every fold-out section
    rows = page.locator(".recipe-row")
    names = [n.strip() for n in rows.locator(".name").all_inner_texts()]
    links = page.locator(".recipe-link").count()
    print(f"{len(names)} recipes, {links} Recipe buttons")
    assert len(names) == len(set(names)), "recipe names must be unique"
    assert links == len(names), "a recipe has no Recipe button"

    if "Classic Lasagna" in names:
        assert rows.nth(names.index("Classic Lasagna")).locator("input").is_checked()
    target = next(n for n in names if n != "Classic Lasagna")
    rows.nth(names.index(target)).locator("input").check()
    page.wait_for_timeout(400)
    assert target in page.evaluate("window.__written.selectedRecipes"), "picking a meal was not saved"
    assert page.locator(".item-row").count() > 0, "shopping list is empty"
    if SHOT:
        page.screenshot(path=SHOT, full_page=True)
    assert not errors, errors
    browser.close()
print("PASS")
