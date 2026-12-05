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
        return ['--surface','--ink','--ink2','--muted','--line','--grid','--strip','--price','--accent','--accent-weak','--s1','--s2','--f-ui','--f-num'].map(v => v + ':' + s.getPropertyValue(v).replaceAll('"', "'")).join(';'); }""")
    total = pg.evaluate("document.querySelector('#kpi .main b').textContent.replace('¥', '')")
    o = b.new_context(viewport={'width': 1200, 'height': 630}, service_workers='block').new_page()
    o.set_content(f"""<html><head>
      <style>svg text{{font-family:var(--f-num);font-size:10.5px;fill:var(--muted)}} svg text.val{{fill:var(--ink)}} .bar{{fill:var(--s1)}} .bar2{{fill:var(--s2)}} .gl{{stroke:var(--grid)}} .ax{{stroke:var(--line)}} .hit{{fill:transparent}} svg{{display:block;width:100%;height:auto}}</style></head>
      <body style="margin:0;width:1200px;height:630px;display:flex;flex-direction:column;background:#fff;font-family:var(--f-ui);color:#0f1111;{vars_css}">
      <div style="background:#131921;color:#fff;height:84px;display:flex;align-items:center;padding:0 48px;font-size:34px;font-weight:700">Amazon注文履歴アナライザー</div>
      <div style="background:#232f3e;color:#fff;height:46px;display:flex;align-items:center;gap:8px;padding:0 40px;font-size:19px">
        <span style="border:1px solid #fff;border-radius:2px;padding:4px 10px;font-weight:700">分析</span><span style="padding:4px 10px">明細</span><span style="padding:4px 10px">解説</span></div>
      <div style="flex:1;display:flex;gap:36px;padding:0 48px;align-items:center">
        <div style="flex:0 0 400px">
          <div style="font-size:28px;line-height:40px;font-weight:700;margin:4px 0 16px">注文履歴のZIPを読み込み、<br>いつ・何に・いくら<br>使ったかを集計</div>
          <div style="font-size:15px;color:#565959;margin-bottom:6px">物品の合計（架空のデータ）</div>
          <div style="font:400 58px/64px var(--f-num);color:var(--price);margin-bottom:24px"><span style="font-size:30px;position:relative;top:-24px;margin-right:2px">¥</span>{total}</div>
          <span style="display:inline-block;background:#ffd814;border:1px solid #fcd200;border-radius:100px;padding:10px 28px;font-size:19px;box-shadow:0 2px 5px rgba(213,217,217,.5)">ブラウザの中だけで集計</span>
        </div>
        <div style="flex:1;border:1px solid #d5d9d9;border-radius:10px;overflow:hidden">
          <div style="background:#f0f2f2;border-bottom:1px solid #d5d9d9;padding:12px 20px;font-size:19px;font-weight:700">年別の購入額</div>
          <div style="padding:10px 16px 14px">{svg}</div>
        </div>
      </div>
      <div style="background:#37475a;color:#fff;height:56px;display:flex;align-items:center;justify-content:center;font-size:18px">読み込んだ注文データは、この端末の外に送りません</div></body></html>""")
    o.wait_for_load_state('networkidle'); o.evaluate("document.fonts.ready"); o.wait_for_timeout(300)
    o.screenshot(path=str(ROOT / 'og.png'))
    pg.click('nav.tabs button[data-tab="items"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'items.png'), full_page=False)
    m = open_page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='light')
    m.screenshot(path=str(OUT / 'mobile.png'))
    b.close()
print('docs/screenshots/ に保存しました')
