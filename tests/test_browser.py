"""Browser regression tests. Run: python tests/test_browser.py (see README)."""
import json, os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text(encoding='utf-8')


def test_session(browser, viewport, pick_kind, screenshot_dir=None):
    page=browser.new_page(viewport=viewport, device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda exc: errors.append(str(exc)))
    seed=viewport['width']
    seed_script=f"<script>let testSeed={seed}; Math.random=()=>{{testSeed=(testSeed*1664525+1013904223)>>>0;return testSeed/4294967296;}};</script>"
    page.set_content(HTML.replace('<head>','<head>'+seed_script,1))
    data=json.loads(page.locator('#exercise-data').text_content())
    assert len(data)==10
    assert len({ex['id'] for ex in data})==10
    action=page.locator('#action')
    orders=[]
    for i,ex in enumerate(data):
        expect(page.locator('#topic')).to_have_text(ex['topic'])
        expect(page.locator('#counter')).to_have_text(f'Exercise {i+1} of 10')
        expect(page.locator('#questionList li')).to_have_count(3)
        for selector in ['#passage','#answer','#feedback','#questionToggle']:
            expect(page.locator(selector)).to_be_hidden()
        assert page.locator('#passageText mark').count()==0
        assert page.locator('#reviews article').count()==0
        expect(action).to_have_text('Read passage')
        if screenshot_dir and i==0: page.screenshot(path=str(screenshot_dir/'01-before.png'),full_page=True)
        action.click()
        expect(page.locator('#passageText')).to_have_text(ex['passage'])
        expect(page.locator('#questions')).to_be_visible()
        expect(page.locator('#answer')).to_be_hidden()
        expect(action).to_have_text('See headings')
        if screenshot_dir and i==0: page.screenshot(path=str(screenshot_dir/'02-reading.png'),full_page=True)
        passage_top=page.locator('#passage').evaluate('(el)=>el.offsetTop')
        action.click()
        expect(page.locator('#options input')).to_have_count(3)
        expect(action).to_be_disabled()
        expect(page.locator('#feedback')).to_be_hidden()
        expect(page.locator('#questionToggle')).to_be_visible()
        assert not page.locator('#questionToggle').evaluate('(el)=>el.open')
        # Passage is unchanged through the transition except potential mobile subtitle wrapping.
        assert abs(page.locator('#passage').evaluate('(el)=>el.offsetTop')-passage_top)<=50
        page.locator('#questionToggle summary').click()
        expect(page.locator('#collapsedQuestions li').first).to_be_visible()
        page.locator('#questionToggle summary').click()
        expect(page.locator('#collapsedQuestions li').first).to_be_hidden()
        ids=page.locator('#options input').evaluate_all('(els)=>els.map(e=>e.value)')
        orders.append(tuple(ids))
        assert set(ids)=={o['id'] for o in ex['options']}
        assert len(ids)==3
        assert {o['kind'] for o in ex['options']}=={'correct','contradiction','unsupported'}
        for j,oid in enumerate(ids):
            assert page.locator('#options label').nth(j).inner_text().endswith(next(o['text'] for o in ex['options'] if o['id']==oid))
        target=next(o for o in ex['options'] if o['kind']==pick_kind)
        other=next(x for x in ids if x!=target['id'])
        page.locator(f'#options input[value="{other}"]').check()
        expect(action).to_be_enabled()
        # Whole row is clickable; change selection before submitting.
        page.locator('#options label').nth(ids.index(target['id'])).click()
        expect(page.locator('#options input:checked')).to_have_count(1)
        expect(page.locator('#options input:checked')).to_have_value(target['id'])
        expect(page.locator('#feedback')).to_be_hidden()
        assert page.locator('#passageText mark').count()==0
        assert page.locator('#options input').evaluate_all('(els)=>els.map(e=>e.value)')==ids
        if screenshot_dir and i==0: page.screenshot(path=str(screenshot_dir/'03-selected.png'),full_page=True)
        action.click()
        expect(page.locator('#feedback')).to_be_visible()
        expect(page.locator('#passage')).to_be_visible()
        expect(page.locator('#passageText')).to_have_text(ex['passage'])
        expect(page.locator('#reviews article')).to_have_count(3)
        assert page.locator('#reviews article').evaluate_all('(els)=>els.map(e=>e.dataset.optionId)')==ids
        expect(page.locator('#reviews .your-choice')).to_have_count(1)
        expect(page.locator(f'#reviews article[data-option-id="{target["id"]}"] .your-choice')).to_have_text('Your choice')
        correct=next(o for o in ex['options'] if o['id']==ex['correctId'])
        correct_letter='ABC'[ids.index(correct['id'])]
        assert page.locator('#resultText').inner_text().startswith(('Correct —' if pick_kind=='correct' else 'Not quite. Best heading:')+' '+correct_letter+'. '+correct['text'])
        for option in ex['options']:
            article=page.locator(f'#reviews article[data-option-id="{option["id"]}"]')
            expect(article.locator('h3')).to_have_text(option['text'])
            assert option['explanation'] in article.inner_text()
        assert page.locator('#options input').evaluate_all('(els)=>els.every(e=>e.disabled)')
        expect(page.locator('#keyList .key-row')).to_have_count(3)
        expect(page.locator('#mapList .map-row')).to_have_count(3)
        for q in ex['questions']:
            for evidence in q['evidence']:
                assert any(evidence.lower() in mark.lower() for mark in page.locator('#passageText mark').all_text_contents()), (ex['topic'],evidence)
        for mapping in ex['mappings']:
            assert any(mapping['source'].lower() in mark.lower() for mark in page.locator('#passageText mark').all_text_contents())
        assert page.locator('#progress').get_attribute('aria-valuenow')==str(i+1)
        page.locator('.back').click()
        expect(page.locator('#passage')).to_be_focused()
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), ('overflow',viewport,ex['topic'])
        if screenshot_dir and i==0: page.screenshot(path=str(screenshot_dir/'04-feedback.png'),full_page=True)
        # Feedback is retained; no automatic advancement.
        expect(page.locator('#topic')).to_have_text(ex['topic'])
        expect(action).to_have_text('Next exercise' if i<9 else 'Finish practice')
        action.click()
    expect(page.locator('#complete')).to_be_visible()
    expect(page.locator('#completeCount')).to_have_text('10 / 10 exercises completed')
    expect(page.locator('#counter')).to_have_text('10 of 10 complete')
    if screenshot_dir: page.screenshot(path=str(screenshot_dir/'05-complete.png'),full_page=True)
    page.locator('#restart').click()
    expect(page.locator('#topic')).to_have_text('Tea')
    expect(page.locator('#passage')).to_be_hidden()
    expect(page.locator('#feedback')).to_be_hidden()
    expect(page.locator('#action')).to_have_text('Read passage')
    assert page.locator('#progress').get_attribute('aria-valuenow')=='0'
    assert not errors, errors
    page.close()
    print(f'PASS: {viewport["width"]}×{viewport["height"]}, 10 {pick_kind} submissions, restart, no JS errors/overflow')
    return orders


def test_keyboard(browser):
    page=browser.new_page(viewport={'width':1280,'height':800})
    page.set_content(HTML)
    page.locator('#action').focus();page.keyboard.press('Enter')
    expect(page.locator('#passage')).to_be_focused()
    page.locator('#action').focus();page.keyboard.press('Enter')
    page.locator('#options input').first.focus();page.keyboard.press('Space')
    expect(page.locator('#options input:checked')).to_have_count(1)
    page.keyboard.press('ArrowDown')
    expect(page.locator('#options input').nth(1)).to_be_checked()
    page.locator('#action').focus();page.keyboard.press('Enter')
    expect(page.locator('#feedback')).to_be_focused()
    expect(page.locator('#reviews article')).to_have_count(3)
    page.close();print('PASS: keyboard reveal, radio navigation and submit')

if __name__=='__main__':
    screenshot_root=os.environ.get('SCREENSHOT_DIR')
    with sync_playwright() as p:
        executable=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
        kwargs={'executable_path':executable} if executable else {}
        browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**kwargs)
        all_orders=[]
        for width,height,kind in [(1366,768,'correct'),(390,844,'contradiction'),(320,700,'unsupported')]:
            shots=Path(screenshot_root)/str(width) if screenshot_root else None
            if shots: shots.mkdir(parents=True,exist_ok=True)
            all_orders.extend(test_session(browser,{'width':width,'height':height},kind,shots))
        assert len(set(all_orders))>=20 # Different exercise IDs plus independently shuffled orders.
        test_keyboard(browser)
        browser.close()
    print('PASS: all 30 answer paths, 3 complete sessions, mobile layouts and keyboard interactions.')
