from pathlib import Path
import json
from playwright.sync_api import sync_playwright
D=json.loads(Path('FACTOR_DEMO.json').read_text()); checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':800});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(Path('factor_reversal_lab.html').read_text())
 for alloc in (12,30):
  page.select_option('#alloc',str(alloc));assert page.locator('#answer').is_hidden()
  arms=[a for a in D['arms'] if a['alloc']==alloc]
  for i in range(62):
   page.locator('#tick').evaluate('(e,i)=>{e.value=i;e.dispatchEvent(new Event("input"))}',i)
   for a in arms:
    f=a['frames'][i];panel=page.locator('[data-arm="'+a['order']+'"]')
    for lane,key in [('A','A'),('B','B'),('P','pocket'),('R','receiver')]:
     assert panel.locator(f'[data-lane="{lane}"][data-occupied="1"]').all_text_contents()==[str(v[1]) for v in f[key]];checks+=1
   assert page.locator('#t').inner_text()==str(arms[0]['frames'][i]['t']);checks+=1
  page.click('#show');assert not page.locator('#answer').is_hidden();assert str(arms[0]['cost']-arms[1]['cost']) in page.locator('#costs').inner_text();checks+=1
 page.click('#reset');assert page.locator('#answer').is_hidden() and page.locator('#t').inner_text()=='59';checks+=1
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks+=1
 page.set_viewport_size({'width':1100,'height':800});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks+=1
 assert not errors,errors;b.close()
Path('FACTOR_LAB_TEST.json').write_text(json.dumps({'checks':checks,'page_errors':errors,'scope':'Chromium set_content of standalone HTML (file URL blocked), occupancy IDs and timestep/cost controls; no user or physical acceptance'},indent=2)+'\n');print(checks)
