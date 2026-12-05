from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs' / 'screenshots'
URL = 'http://localhost:8765/index.html'

def open_page(b, **ctx):
    pg = b.new_context(service_workers='block', **ctx).new_page()
    pg.goto(URL); pg.wait_for_load_state('networkidle')
    pg.evaluate("localStorage.removeItem('amazon-order-analyzer-inputs')"); pg.reload(); pg.wait_for_load_state('networkidle')
    pg.click('#demo'); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('toast').hidden = true")
    pg.wait_for_timeout(300)
    return pg

def scroll_to(pg, sel):
    pg.evaluate(f"window.scrollTo(0, document.querySelector('{sel}').getBoundingClientRect().top + scrollY - document.querySelector('header.top').offsetHeight - 12)")
    pg.wait_for_timeout(200)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = open_page(b, viewport={'width': 1100, 'height': 1000}, color_scheme='light')
    pg.screenshot(path=str(OUT / 'main.png'), full_page=False)
    scroll_to(pg, '#catBox')
    pg.screenshot(path=str(OUT / 'detail.png'), full_page=False)
    svg = pg.evaluate("document.querySelector('#figYear svg').outerHTML")
    vars_css = pg.evaluate("""() => { const s = getComputedStyle(document.documentElement);
        return ['--surface','--ink','--ink2','--muted','--line','--grid','--accent','--accent-weak','--s1','--s2','--f-ui','--f-num'].map(v => v + ':' + s.getPropertyValue(v)).join(';'); }""")
    o = b.new_context(viewport={'width': 1200, 'height': 630}, service_workers='block').new_page()
    o.set_content(f"""<html><head>
      <style>svg text{{font-family:var(--f-num);font-size:10.5px;fill:var(--muted)}} .bar{{fill:var(--s1)}} .bar2{{fill:var(--s2)}} .gl{{stroke:var(--grid)}} .ax{{stroke:var(--line)}} .hit{{fill:transparent}} svg{{display:block;width:100%;height:auto}}</style></head>
      <body style="margin:0;width:1200px;height:630px;background:#232f3e;font-family:Arial,Meiryo,sans-serif;color:#fff;display:flex;align-items:center;gap:40px;padding:0 64px;box-sizing:border-box;{vars_css}">
      <div style="flex:0 0 440px"><div style="font-size:46px;font-weight:700;line-height:1.3;margin:0 0 22px">Amazon注文履歴<br>アナライザー</div>
      <div style="font-size:24px;line-height:1.6;opacity:.92">注文履歴のZIPを読み込み、<br>いつ・何に・いくら使ったかを<br>ブラウザの中だけで集計</div></div>
      <div style="flex:1;background:#fff;border-radius:16px;padding:14px">{svg}</div></body></html>""")
    o.wait_for_load_state('networkidle'); o.evaluate("document.fonts.ready"); o.wait_for_timeout(300)
    o.screenshot(path=str(ROOT / 'og.png'))
    pg.click('nav.tabs button[data-tab="items"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'items.png'), full_page=False)
    m = open_page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    m.screenshot(path=str(OUT / 'mobile.png'))
    b.close()
print('docs/screenshots/ に保存しました')
