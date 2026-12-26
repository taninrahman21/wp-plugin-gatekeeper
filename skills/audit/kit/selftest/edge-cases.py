#!/usr/bin/env python3
"""
Edge cases for scan.py: each one is a tiny plugin made in a temp folder, with what the scanner must or must not say.
run.sh checks that planted violations are found; this file checks different ways to write the same code, and safe
code that looks similar. Add a case here for every false alarm or miss you fix.

Usage: python3 -I selftest/edge-cases.py     (exit 1 when a case is wrong)
"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scan.py')
HEAD="<?php\n/**\n * Plugin Name: Demo Thing\n * Version: 1.0.0\n * Text Domain: demo-thing\n */\nif ( ! defined( 'ABSPATH' ) ) exit;\n"
def scan(files,tags='a, b'):
    d=tempfile.mkdtemp(); r=d+'/demo-thing'; os.makedirs(r)
    f={'demo-thing.php':HEAD,'readme.txt':f'=== Demo Thing ===\nContributors: demo\nTags: {tags}\nStable tag: 1.0.0\n\nShort.\n'}
    for k,v in files.items(): f[k]=(HEAD+v if k=='demo-thing.php' else v)
    for k,v in f.items():
        os.makedirs(os.path.dirname(f'{r}/{k}'),exist_ok=True); open(f'{r}/{k}','w').write(v)
    p=subprocess.run([sys.executable,'-I',K,r],capture_output=True,text=True); shutil.rmtree(d)
    if p.returncode: return {'CRASH':[p.stderr[-400:]]},p.stderr
    s={};c=''
    for l in p.stdout.split('\n'):
        if l.startswith('## '): c=l[3:]; s[c]=[]
        elif l.strip(): s.setdefault(c,[]).append(l)
    return s,p.stdout
def sec(s,k): return '\n'.join('\n'.join(v) for n,v in s.items() if n.startswith(k))
bad = total = 0
def t(name,got,want):
    global bad, total; total += 1
    if bool(got)!=want: bad+=1; print('WRONG',name,'| want',want,'|',str(got)[:200])
# tags
for k in (0,1,5,6,12,13):
    s,o=scan({},', '.join('t%d'%i for i in range(k))); t(f'tags {k}','OVER 5' in o,k>5)
# A66
W=lambda x:{'demo-thing.php':x}
A=[('plain',"if ( ! function_exists( 'demo_a' ) ) { function demo_a() {} }",1),('tight',"if(!function_exists('demo_a')){function demo_a(){}}",1),('alt syntax',"if ( ! function_exists( 'demo_a' ) ) :\nfunction demo_a() {}\nendif;",1),
('comment between',"if ( ! function_exists( 'demo_a' ) ) {\n/**\n * Doc.\n */\nfunction demo_a() {} }",1),('double quotes','if ( ! function_exists( "demo_a" ) ) { function demo_a() {} }',1),('starts with str',"if ( ! function_exists( 'streamer_a' ) ) { function streamer_a() {} }",1),
('second in block',"if ( ! function_exists( 'demo_a' ) ) { define('DEMO_X',1); function demo_a() {} }",1),
('no braces',"if ( ! function_exists( 'demo_a' ) )\n function demo_a() {}",1),
('namespaced',"if ( ! function_exists( __NAMESPACE__ . '\\\\demo_a' ) ) { function demo_a() {} }",1),
('false === ',"if ( false === function_exists( 'demo_a' ) ) { function demo_a() {} }",1),
('call only',"if ( ! function_exists( 'get_plugins' ) ) { require_once ABSPATH . 'x.php'; }",0),('commented out',"// if ( ! function_exists( 'demo_a' ) ) { function demo_a() {} }",0),('polyfill wp',"if ( ! function_exists( 'wp_date' ) ) { function wp_date() {} }",0),('polyfill php',"if ( ! function_exists( 'str_contains' ) ) { function str_contains() {} }",0),
('fs',"if ( ! function_exists( 'demo_fs' ) ) { function demo_fs() { global $f; return $f; } }",0),('other fn',"if ( ! function_exists( 'other_x' ) ) { function demo_a() {} }",0),('positive guard',"if ( function_exists( 'demo_a' ) ) { return; } function demo_a() {}",0)]
for k,c,w in A: t('A66 '+k,sec(scan(W(c))[0],'[A66] Own'),bool(w))
t('A66 vendor lib',sec(scan({'vendor/x/f.php':"<?php if ( ! function_exists( 'xx_a' ) ) { function xx_a() {} }"})[0],'[A66] Own'),False)
# A81 freemius
FS="<?php class Freemius { function get_local_icon_url() {} }"; INIT="function demo_fs(){ return fs_dynamic_init( array( 'id'=>'1', 'slug' => 'demo-thing' ) ); }\n"
def ic(files): return 'Freemius icon' in scan(files)[1]
b={'demo-thing.php':INIT,'vendor/freemius/includes/class-freemius.php':FS,'vendor/freemius/assets/img/plugin-icon.png':'x'}
t('icon missing',ic(b),True); t('icon png',ic({**b,'vendor/freemius/assets/img/demo-thing.png':'x'}),False); t('icon svg',ic({**b,'vendor/freemius/assets/img/demo-thing.svg':'x'}),False)
t('icon other slug',ic({**b,'vendor/freemius/assets/img/demo-thing-pro.png':'x'}),True)
t('icon filter',ic({**b,'demo-thing.php':INIT+"demo_fs()->add_filter( 'plugin_icon', function(){ return __DIR__.'/i.png'; } );"}),False)
t('icon fs_ filter',ic({**b,'inc/a.php':"<?php add_filter( 'fs_plugin_icon_demo-thing', 'x' );"}),False)
t('icon filter commented',ic({**b,'demo-thing.php':INIT+"// demo_fs()->add_filter( 'plugin_icon', 'x' );"}),True)
t('icon filter block comment',ic({**b,'demo-thing.php':INIT+"/* demo_fs()->add_filter( 'plugin_icon', 'x' ); */"}),True)
t('icon sdk doc mention',ic({**b,'vendor/freemius/start.php':"<?php // add_filter('plugin_icon'"}),True)
t('no freemius',ic({}),False); t('sdk root folder',ic({'demo-thing.php':INIT,'freemius/includes/class-freemius.php':FS}),True)
t('no img dir',ic({'demo-thing.php':INIT,'vendor/freemius/includes/class-freemius.php':FS}),True)
# C16
C=[('direct','const a=JSON.parse(e.dataset.attributes);',1),('var','const r=n.dataset.attributes;if(r){const o=JSON.parse(r)}',1),('getAttribute','var a=JSON.parse(el.getAttribute("data-attributes"));',1),('jquery attr',"var a=JSON.parse($(this).attr('data-settings'));",1),
('optional chain','const o=JSON.parse(w?.dataset?.options||"{}");',1),('destructure','const {attributes:a,x}=el.dataset;const b=JSON.parse(a);',1),('bracket','const a=JSON.parse(e.dataset["attrs"]);',1),('decode','const a=JSON.parse(decodeURIComponent(e.dataset.attrs));',1),('atob','const a=JSON.parse(atob(e.dataset.attrs));',1),
('innerHTML','e.innerHTML=e.dataset.caption;',1),('insertAdjacent','e.insertAdjacentHTML("beforeend",e.dataset.caption);',1),('jq html','$(e).html(e.dataset.caption);',1),('jquery data html',"$(e).html($(e).data('caption'));",1),('var to innerHTML','const c=e.dataset.caption;e.innerHTML=c;',1),
('spread opts','new Plyr(e,{...JSON.parse(e.dataset.options)});',1),('href','a.href=e.dataset.url;',1),('fetch','fetch(e.dataset.endpoint);',1),
('text','e.textContent=e.dataset.tab;',0),('flag','if(e.dataset.open==="1")e.classList.add("o");',0),('set','e.dataset.ready="true";',0),('json other','const a=JSON.parse(localStorage.getItem("x"));',0),('compare innerHTML','if(e.innerHTML===e.dataset.x)y();',0),('comment','// const a=JSON.parse(e.dataset.attributes);',0)]
for k,c,w in C: t('C16 '+k,sec(scan({'build/view.js':c})[0],'[A60 · C16]'),bool(w))
r=scan({'build/admin/dashboard.js':C[0][1]})[0]; t('C16 admin separate','admin scripts' in sec(r,'[A60 · C16]') and 'JSON ·' not in sec(r,'[A60 · C16]'),True)
r=scan({'build/administrator-list/view.js':C[0][1]})[0]; t('C16 not admin name','JSON ·' in sec(r,'[A60 · C16]'),True)
t('A66 many in guard',sec(scan(W("if ( ! function_exists( 'demo_a' ) ) { function x1() { if(1){} } function demo_a() {} }"))[0],'[A66] Own'),True)
t('A66 after block',sec(scan(W("if ( ! function_exists( 'demo_a' ) ) { do_x(); } function demo_a() {}"))[0],'[A66] Own'),False)
for k,c,w in [('text var','const c=e.dataset.caption;e.textContent=c;',0),('var reuse','const c=e.dataset.x;f(c)}function g(c){z.innerHTML=c}',0),('var href','const u=e.dataset.url;a.href=u;',1),('parseInt','const i=parseInt(e.dataset.id,10);z.innerHTML=`<b>${i}</b>`;',0),('src only','img.src=e.dataset.src;',0)]: t('C16 '+k,sec(scan({'build/view.js':c})[0],'[A60 · C16]'),bool(w))
r=scan({'assets/frontend.min.js':C[0][1]})[0]; t('own min.js','JSON ·' in sec(r,'[A60 · C16]'),True)
r=scan({'assets/frontend.min.js':C[0][1],'assets/frontend.js':'x=1;'})[0]; t('min with readable copy',sec(r,'[A60 · C16]'),False)
r=scan({'build/blocks/admin-notes/view.js':C[0][1]})[0]; t('view.js in admin-named block','JSON ·' in sec(r,'[A60 · C16]'),True)
CASES=[]
def q(name,files,key,want,sub='',exact=None): CASES.append((name,files,key,want,sub))
BJ='{"name":"demo/x","title":"X"}'; DEP="<?php return array('dependencies' => array('wp-data'%s), 'version' => '1');"
def blk(js,extra='',bj=BJ): return {'build/x/index.js':js,'build/x/block.json':bj,'build/x/index.asset.php':DEP%extra}
G='[A76 · C18]'
for n,js,w in [('chain','const t=select("core/editor").getCurrentPostType();',1),('single quotes',"const t=wp.data.select('core/editor').getX();",1),('destructure','const {getX}=select("core/editor");getX();',1),('useSelect','useSelect(e=>e("core/editor").getX());',1),('compiled','(0,s.select)("core/editor").getX()',1),('dispatch','dispatch("core/editor").savePost();',1),('edit-post','select("core/edit-post").getX();',1),('newline','select( "core/editor" )\n  .getX();',1),
('bracket','select("core/editor")["getX"]();',1),('var unguarded','const e=select("core/editor");const t=e.getX();',1),
('optional','select("core/editor")?.getX?.();',0),('default obj','const {getX}=select("core/editor")||{};',0),('nullish obj','const {getX}=select("core/editor")??{};',0),('and guard','const t=select("core/editor")&&select("core/editor").getX();',0),('ternary','const t=select("core/editor")?select("core/editor").getX():null;',0),('var guarded','const e=select("core/editor");const t=e&&e.getX();',0),('var optional','const e=select("core/editor");const t=e?.getX();',0),('comment','// select("core/editor").getX();',0),('block-editor','select("core/block-editor").getX();',0),('if guard','if(select("core/editor")){select("core/editor").getX()}',0),('paren obj','const {getX}=(select("core/editor")||{});',0)]: q('C18 '+n,blk(js),G,w)
J='select("core/editor").getX();'
q('C18 dep wp-editor',blk(J,", 'wp-editor'"),G,0); q('C18 dep wp-edit-post',blk(J,", 'wp-edit-post'"),G,0); q('C18 inserter false',blk(J,bj='{"supports":{"inserter":false}}'),G,0); q('C18 parent',blk(J,bj='{"parent":["demo/y"]}'),G,0)
q('C18 php deps',{'blocks/b.js':'registerBlockType("a/b",{});'+J,'demo-thing.php':"wp_register_script( 'b', plugins_url( 'blocks/b.js', __FILE__ ), array( 'wp-blocks', 'wp-editor' ), '1', true );"},G,0)
q('C18 php deps none',{'blocks/b.js':'registerBlockType("a/b",{});'+J,'demo-thing.php':"wp_register_script( 'b', plugins_url( 'blocks/b.js', __FILE__ ), array( 'wp-blocks' ), '1', true );"},G,1)
q('C18 not a block',{'build/side.js':J},G,0)
H='[A22 · A39 · C17]'; U='https://tpl.vendor.test-site.io/a%d.pdf'
q('C17 json',{'t.json':'[{"s":"https://tpl.vendor.io/a.pdf"}]'},H,1); q('C17 json escaped',{'t.json':r'[{"s":"https:\/\/tpl.vendor.io\/x\/a.pdf"}]'},H,1); q('C17 query',{'t.json':'[{"s":"https://tpl.vendor.io/a.jpg?v=2"}]'},H,1)
q('C17 js 5',{'assets/t.js':'x=['+','.join('"%s"'%('https://tpl.vendor.io/%d.png'%i) for i in range(5))+']'},H,1); q('C17 js 1 stray',{'assets/t.js':'x="https://tpl.vendor.io/1.png"'},H,0)
q('C17 php 5',{'inc/t.php':'<?php return array('+','.join("'https://tpl.vendor.io/%d.png'"%i for i in range(5))+');'},H,1)
q('C17 avif',{'t.json':'[{"s":"https://tpl.vendor.io/a.avif"}]'},H,1); q('C17 docx',{'t.json':'[{"s":"https://tpl.vendor.io/a.docx"}]'},H,1)
q('C17 w.org',{'t.json':'[{"s":"https://ps.w.org/x/a.png"}]'},H,0); q('C17 local',{'t.json':'[{"s":"assets/a.png"}]'},H,0); q('C17 example',{'t.json':'[{"s":"https://example.com/a.png"}]'},H,0); q('C17 page link',{'t.json':'[{"s":"https://tpl.vendor.io/demo/"}]'},H,0); q('C17 lang',{'languages/x.json':'{"s":"https://tpl.vendor.io/a.png"}'},H,0)
q('C17 composer/package',{'package.json':'{"funding":"https://img.vendor.io/a.svg"}'},H,0)
T={'t.json':'[{"s":"https://tpl.vendor.io/a.pdf"}]'}
IMP='<?php class A { public function import_item( $u ) { %s } }'
q('imp no copy',{**T,'i.php':IMP%"update_post_meta( 1, 'x', $u );"},H,1,'uploads: NO'); q('imp copy',{**T,'i.php':IMP%"$id = media_sideload_image( $u ); update_post_meta( 1, 'x', $id );"},H,1,'uploads: yes')
q('imp comment copy',{**T,'i.php':IMP%"/* no media_sideload_image() yet */ update_post_meta( 1, 'x', $u );"},H,1,'uploads: NO')
q('imp helper same file',{**T,'i.php':"<?php class A { function import_item( $u ) { $n = $this->store( $u ); update_post_meta( 1, 'x', $n ); } function store( $u ) { return media_sideload_image( $u ); } }"},H,1,'in a function it calls')
q('imp brace in string',{**T,'i.php':IMP%"$s = '}'; update_post_meta( 1, 'x', $u );"},H,1,'uploads: NO')
P='[A12 · C19]'; PRO="<?php function demo_pro_features() { return array( __( 'Enable Printing', 'd' ), __( 'Reader Mode', 'd' ), __( 'Side Bar', 'd' ) ); }\n"
c=lambda x: {'p.php':PRO,'s.php':'<?php '+x}
q('C19 same',c("$a = array( 'id' => 'p', 'type' => 'switcher', 'title' => __( 'Enable Printing', 'd' ) );"),P,1); q('C19 case diff',c("$a = array( 'id' => 'p', 'type' => 'switcher', 'title' => __( 'Enable printing', 'd' ) );"),P,1)
q('C19 js control',{'p.php':PRO,'build/e.js':'c(ToggleControl,{label:__("Enable Printing","d"),onChange:f})'},P,1); q('C19 none',c("$a = array( 'id' => 'p', 'type' => 'switcher', 'title' => __( 'Other', 'd' ) );"),P,0)
q('C19 heading',c("echo '<h2>' . __( 'Enable Printing', 'd' ) . '</h2>';"),P,0); q('C19 comment',c("// array( 'id' => 'p', 'type' => 'switcher', 'title' => 'Enable Printing' );"),P,0)
q('C19 two pro lists',{'p.php':PRO,'s.php':PRO.replace('demo_pro','demo2_pro')},P,0)
q('C19 locked pro field',c("$a = array( 'id' => 'p', 'type' => 'switcher', 'class' => 'pro-only', 'title' => __( 'Enable Printing', 'd' ) );"),P,0)
A4='[A4 · C9]'
q('A4 no src',{'build/a.js':'x'},A4,1); q('A4 src',{'build/a.js':'x','src/a.js':'x'},A4,0); q('A4 no build',{'assets/a.js':'x'},A4,0); q('A4 dist',{'dist/a.js':'x'},A4,1); q('A4 nested src',{'build/a.js':'x','blocks/src/a.js':'x'},A4,0); q('A4 php-only src',{'build/a.js':'x','src/A.php':'<?php '},A4,1); q('A4 min with readable',{'assets/a.min.js':'x','assets/a.js':'x'},A4,0); q('A4 dist css only',{'dist/a.css':'x'},A4,0)
def go(c):
    n,f,k,w,sub=c; s,o=scan(f); g=sec(s,k); return n,w,sub,g,'CRASH' in s
with ThreadPoolExecutor(4) as ex:
    for n,w,sub,g,cr in ex.map(go,CASES):
        ok=(bool(g)==bool(w)) and (sub in g) and not cr
        if not ok: bad+=1; print('WRONG',n,'| want',w,sub,'|',g[:170].replace('\n',' / '))
total += len(CASES)
print(f'edge cases: {total - bad}/{total} as expected')
sys.exit(1 if bad else 0)
