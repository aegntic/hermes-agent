# CloakBrowser Web Panel Automation Patterns

## SPA Login with JS-based Submit

Panels using `onclick="_login()"` on `type="button"` elements need browser click, not form submit:

```python
from cloakbrowser import launch

browser = launch(headless=True, humanize=True,
    args=['--ignore-certificate-errors', '--disable-web-security'])
page = browser.new_page()

page.goto("https://panel.example.com/login", timeout=30000, wait_until="networkidle")
page.fill('input[name=username]', 'user')
page.fill('input[name=password]', 'pass')
page.click('button[name=Submit]')  # ← this triggers _login()
time.sleep(4)  # Wait for AJAX redirect
```

**Pitfall**: Pressing Enter on password field with `type="button"` doesn't submit. Must click the button.

## Bootstrap Tab Activation (Hidden Elements)

Bootstrap SPA tabs load all content in hidden `div.tab-pane` elements. Clicking tab links via Playwright may not work because the SPA router intercepts clicks. Direct DOM manipulation is more reliable:

```python
# Force tab visibility via JS
page.evaluate("""() => {
    var pane = document.getElementById('targettab');
    if (pane) {
        pane.style.display = 'block';
        pane.classList.add('active', 'show');
        // Hide other panes
        document.querySelectorAll('.tab-pane').forEach(function(p) {
            if (p !== pane) {
                p.style.display = 'none';
                p.classList.remove('active', 'show');
            }
        });
    }
}""")
time.sleep(2)
```

**Pitfall**: `element.fill()` on hidden elements times out after 30s with `humanize=True`. Use direct JS value assignment for hidden elements:

```python
# Works for hidden elements:
page.evaluate("""() => {
    var inputs = document.querySelectorAll('input[type=password]');
    for (var i of inputs) {
        i.value = 'new_password';
        i.dispatchEvent(new Event('input', {bubbles: true}));
        i.dispatchEvent(new Event('change', {bubbles: true}));
    }
}""")
```

## Session Token Rotation

Panels using `?_v=TOKEN` for session management regenerate tokens on each navigation. Never hardcode tokens — extract fresh from each page load:

```python
# From services listing:
token = page.evaluate("""() => {
    var rows = document.querySelectorAll('tr');
    for (var row of rows) {
        if (row.innerText.includes('vps-name')) {
            var links = row.querySelectorAll('a');
            for (var l of links) {
                if (l.href.includes('control.php')) {
                    return new URL(l.href).searchParams.get('_v');
                }
            }
        }
    }
    return '';
}""")
```

## API Calls from Browser Context

When panel has AJAX API endpoints, call them from the authenticated page context:

```python
resp = page.evaluate("""
async () => {
    var fd = new FormData();
    fd.append('act', 'rootpassword');
    fd.append('vi', 'VPS_ID');
    fd.append('opt', 'new_password');
    var r = await fetch('/_vm_remote.php', {method: 'POST', body: fd});
    return await r.json();
}
""")
```

This preserves cookies, CSRF tokens, and referrer headers automatically.

## JSON Rendering in `<pre>` Tags

When navigating directly to API endpoints that return JSON, Chromium wraps responses in `<html><body><pre>...</pre></body></html>`. Parse with:

```python
raw = page.content()
if '<pre>' in raw:
    json_start = raw.find('<pre>') + 5
    json_end = raw.find('</pre>')
    data = json.loads(raw[json_start:json_end])
```

This only affects `page.goto()` to JSON URLs. `page.evaluate()` with `fetch()` returns raw JSON.

## Page Origin for fetch()

`page.evaluate()` with `fetch()` from `about:blank` fails — no origin, CORS blocks. Always navigate to a page on the target domain first:

```python
page.goto("https://clob.polymarket.com/markets?limit=1")  # Establish origin
resp = page.evaluate("fetch('https://clob.polymarket.com/auth', {...})")  # Works
```
