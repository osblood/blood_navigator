// The Navigator in a page. `?app=hero_proc/proc` shows only that app, with `&page=ADDRESS` and `&hero=NAME`. `&theme=dark` or
// `light` goes before what was chosen last. All runs in surface.wasm, which has no network: what it wants comes out as JSON,
// and is done here.
import { start } from './host.js'
import { EV } from './abi.js'

const query = new URLSearchParams(location.search)
const app = query.get('app') ?? ''
const said = { light: 1, dark: 2 }[query.get('theme')] ?? 0
const root = document.documentElement

// What hnav keeps in files, for this browser.
const KEPT = 'blood_navigator.'
// From which second on the clock of the visitor is how many seconds ahead of UTC: from, ahead, from, ahead.
const zone = () => {
  const ahead = t => -60 * new Date(t * 1000).getTimezoneOffset(), week = 604800, from = 631152000
  const out = [from, ahead(from)]
  for (let t = from + week; t < 2524608000; t += week) {
    if (ahead(t) === out.at(-1)) continue
    let low = t - week, high = t
    while (high - low > 60) { const mid = low + Math.floor((high - low) / 120) * 60; if (ahead(mid) === out.at(-1)) low = mid; else high = mid }
    out.push(high, ahead(t))
  }
  return out
}
const kept = name => { try { return localStorage.getItem(KEPT + name) ?? '' } catch { return '' } }
const keep = (name, text) => { try { localStorage.setItem(KEPT + name, text) } catch { /* a private window keeps nothing */ } }
root.dataset.theme = said === 2 || !said && kept('theme').includes('THEME_DARK=true') ? 'dark' : 'light'

const encoder = new TextEncoder(), decoder = new TextDecoder()
const NAME = /^[A-Za-z0-9_-][A-Za-z0-9_.-]*$/
const good = x => NAME.test(x)

/** The page of one app. */
function addressOf(name, page, hero) {
  const q = new URLSearchParams({ app: name })
  if (page) q.set('page', page)
  if (hero !== 'local') q.set('hero', hero)
  if (said) q.set('theme', root.dataset.theme)
  return `${location.pathname}?${q}`
}

function fail(err) {
  const box = document.getElementById('error')
  box.hidden = false
  box.textContent = err?.message ?? String(err)
  console.error(err)
}

/** One call through the router: the body of its answer. Throws a text that a person can read. */
async function call({ hero, service, domain, method, text: params }) {
  if (!good(hero) || !good(service) || !good(domain)) throw Error(`${service}/${domain} is not a service`)
  const at = `/${hero}/${service}/api/${domain}`
  // No service answers this one itself: the router has the description of every domain.
  const known = method === 'rpc.discover'
  let r, text
  try {
    r = known ? await fetch(`${at}/openrpc.json`) : await fetch(`${at}/rpc`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: `{"jsonrpc":"2.0","id":1,"method":${JSON.stringify(method)},"params":${params || '{}'}}`,
    })
    text = await r.text()
  } catch (err) { throw Error(`${service} does not answer: ${err.message}`) }
  if (known && r.ok) return `{"jsonrpc":"2.0","id":1,"result":${text}}`
  if (r.ok || text.startsWith('{')) return text
  throw Error(`${service} answered ${r.status}${text ? `: ${text}` : ''}`)
}

/** Reads server-sent events until they end. */
async function follow({ hero, service, domain, text: args }, signal, opened, event) {
  if (!good(hero) || !good(service) || !good(domain)) throw Error(`${service}/${domain} is not a service`)
  const r = await fetch(`/${hero}/${service}/api/${domain}/events${args ? `?${args}` : ''}`, { headers: { accept: 'text/event-stream' }, signal })
  if (!r.ok) throw Error(`${domain} answered ${r.status}: ${await r.text()}`)
  opened()
  const reader = r.body.pipeThrough(new TextDecoderStream()).getReader()
  let rest = ''
  for (;;) {
    const { done, value } = await reader.read()
    if (done) return
    rest = (rest + value).replace(/\r\n/g, '\n')
    for (let end; (end = rest.indexOf('\n\n')) >= 0; rest = rest.slice(end + 2)) {
      let name = 'message'
      const data = []
      for (const line of rest.slice(0, end).split('\n')) {
        if (line.startsWith('event:')) name = line.slice(6).trim()
        else if (line.startsWith('data:')) data.push(line.slice(line[5] === ' ' ? 6 : 5))
      }
      if (data.length) event(name, data.join('\n'))
    }
  }
}

/** The exports `page_*`, with their texts as JavaScript has them. */
function bridge({ exports: e, handle }) {
  // Every text is put in the memory of the module for the time of one call.
  const lend = (texts, use) => {
    const held = []
    try {
      for (const t of texts) {
        const b = encoder.encode(t)
        const p = e.blood_alloc(Math.max(b.length, 1), 16) >>> 0
        if (!p) throw Error('the page has no memory left')
        held.push([p, Math.max(b.length, 1), b])
      }
      for (const [p, , b] of held) new Uint8Array(e.memory.buffer, p, b.length).set(b)
      return use(...held.flatMap(([p, , b]) => [p, b.length]))
    } finally { for (const [p, n] of held) e.blood_free(p, n) }
  }
  const taken = n => {
    const p = e.blood_alloc(n, 16) >>> 0
    if (!p) throw Error('the page has no memory left')
    try { e.page_take(handle, p, n); return decoder.decode(new Uint8Array(e.memory.buffer, p, n)) } finally { e.blood_free(p, n) }
  }
  return {
    start: () => lend([JSON.stringify({ theme: kept('theme'), prefs: kept('prefs'), hero: kept('hero'), role: kept('role'), zone: zone(), zone_name: Intl.DateTimeFormat().resolvedOptions().timeZone ?? '' }), app, query.get('page') ?? '', query.get('hero') ?? ''],
      (...t) => e.page_start(handle, BigInt(-60 * new Date().getTimezoneOffset()), said, ...t)),
    note: (tab, text, bad = false) => lend([text], (...t) => e.page_note(handle, BigInt(tab), bad ? 1 : 0, ...t)),
    tick: () => !!e.page_tick(handle, BigInt(Date.now()), innerWidth, innerHeight),
    wants: () => { const n = e.page_wants(handle) >>> 0; return n ? JSON.parse(taken(n)) : [] },
    unsaved: () => !!e.page_unsaved(handle),
    title: () => { const n = e.page_title(handle) >>> 0; return n ? taken(n) : '' },
    waits: () => !!e.page_waits(handle),
    reply: (w, ok, body) => lend([body], (...t) => e.page_reply(handle, BigInt(w.tab), BigInt(w.id), BigInt(Date.now()), ok ? 1 : 0, ...t)),
    streamOpen: w => e.page_stream_open(handle, BigInt(w.tab), BigInt(w.id)),
    streamEvent: (w, name, data) => lend([name, data], (...t) => e.page_stream_event(handle, BigInt(w.tab), BigInt(w.id), ...t)),
    streamEnd: (w, why) => lend([why], (...t) => e.page_stream_end(handle, BigInt(w.tab), BigInt(w.id), ...t)),
    areas: () => { const n = e.page_areas(handle) >>> 0; return n ? JSON.parse(taken(n)) : null },
    areaFocus: id => e.page_area_focus(handle, BigInt(id)),
    areaEdit: (id, text) => lend([text], (...t) => e.page_area_edit(handle, BigInt(id), ...t)),
    binds: (key, mods) => !!e.page_binds(handle, key, mods),
    pasted: (w, text) => lend([text], (...t) => e.page_pasted(handle, BigInt(w.tab), BigInt(w.id), ...t)),
  }
}

// The numbers that Blood has for the keys without a letter: ui_host_abi.h.
const KEYS = {
  Tab: 9, Enter: 13, Escape: 27, Backspace: 127, ArrowUp: 0xF700, ArrowDown: 0xF701, ArrowLeft: 0xF702, ArrowRight: 0xF703,
  Insert: 0xF727, Delete: 0xF728, Home: 0xF729, End: 0xF72B, PageUp: 0xF72C, PageDown: 0xF72D,
}
for (let i = 1; i <= 12; i++) KEYS[`F${i}`] = 0xF703 + i

/** Gives the keys to the Navigator that host.js of `ui.web` leaves to the browser. */
function keys(nav, send, surface) {
  addEventListener('keydown', e => {
    if (e.isComposing || e.defaultPrevented) return
    const at = document.activeElement
    if (at && at !== document.body && !surface.contains(at)) return
    const letter = [...e.key].length === 1
    const key = letter ? e.key.toLowerCase().codePointAt(0) : KEYS[e.key]
    if (!key) return
    // As in a window on Linux: the Ctrl key is the main one, as Cmd is on a Mac.
    const main = e.ctrlKey || e.metaKey
    const mods = (main ? 1 : 0) | (e.shiftKey ? 2 : 0) | (e.altKey ? 4 : 0)
    const terminal = at?.ariaLabel === 'Terminal' && !e.metaKey
    const typing = at?.tagName === 'INPUT'
    // AltGr makes letters with Ctrl and Alt.
    const text = letter && (!main && !e.altKey || e.getModifierState('AltGraph'))
    let take = terminal || nav.binds(key, mods)
    // A <textarea> has all other keys for itself: host.js does not know it.
    if (!take && at?.tagName === 'TEXTAREA') { e.stopImmediatePropagation(); return }
    if (!take && typing) take = e.key === 'ArrowUp' || e.key === 'ArrowDown'
    // A button takes Enter and Space from the browser.
    else if (!take) take = !main && e.key !== 'Tab' && !(at?.tagName === 'BUTTON' && (e.key === 'Enter' || e.key === ' '))
    if (!take) return
    e.preventDefault()
    e.stopImmediatePropagation()
    // Never both: a letter is a text, unless Ctrl makes a shortcut of it. The space bar is a key.
    const again = e.repeat ? 16 : 0
    if (text && e.key !== ' ') send(EV.text, (e.shiftKey ? 2 : 0) | again, 0, e.key.codePointAt(0))
    else send(EV.key, mods | again, key)
  }, { capture: true })
}

/** Keeps a <textarea> over each field of more lines: see web/areas.blood. */
function areas(nav, draw, surface) {
  const base = document.getElementById('areas'), over = document.createElement('div')
  over.className = 'areas'
  surface.append(over)
  const nodes = new Map()
  const px = l => l.map(x => `${x}px`).join(' ')

  function make(id) {
    const el = document.createElement('textarea'), was = { el, focus: false, value: '', composing: false }
    el.spellcheck = false
    const tell = () => { if (!was.composing && el.value !== was.value) { was.value = el.value; nav.areaEdit(id, el.value); draw() } }
    el.addEventListener('input', tell)
    el.addEventListener('compositionstart', () => { was.composing = true })
    el.addEventListener('compositionend', () => { was.composing = false; tell() })
    el.addEventListener('focus', () => { if (!was.focus) { was.focus = true; nav.areaFocus(id); draw() } })
    // The page below is not to take the pointer, and the wheel only when there is nothing to scroll here.
    for (const n of ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click', 'copy', 'cut', 'paste']) el.addEventListener(n, e => e.stopPropagation())
    el.addEventListener('wheel', e => { if (el.scrollHeight > el.clientHeight + 1) e.stopPropagation() }, { passive: true })
    return was
  }

  // host.js keeps the focus where it is when something else is pressed.
  addEventListener('pointerdown', e => { const at = document.activeElement; if (at?.tagName === 'TEXTAREA' && e.target !== at) at.blur() }, { capture: true })

  return list => {
    const live = new Set(list.map(a => a.id))
    for (const [id, was] of nodes) if (!live.has(id)) { nodes.delete(id); was.el.remove() }
    for (const a of list) {
      const was = nodes.get(a.id) ?? make(a.id), { el } = was, [x, y, w, h] = a.at, [cx, cy, cw, ch] = a.seen
      nodes.set(a.id, was)
      const home = a.over ? over : base
      if (el.parentNode !== home) home.append(el)
      const cut = [cy - y, x + w - cx - cw, y + h - cy - ch, cx - x].map(n => Math.max(0, n))
      el.style.cssText = `transform: translate(${x}px, ${y}px); width: ${w}px; height: ${h}px; padding: ${px(a.pad)}; font-size: ${a.size}px; line-height: ${a.line > 0 ? `${a.line}px` : 1.21}; font-family: ${a.mono ? 'ui-monospace, monospace' : 'BloodInter, system-ui, sans-serif'}; clip-path: inset(${px(cut)});${a.value && a.ink.length ? ` color: rgba(${a.ink.slice(0, 3)}, ${a.ink[3] / 255})` : ' color: var(--ink)'}`
      if (el.ariaLabel !== a.name) el.ariaLabel = a.name
      if (el.placeholder !== a.hint) el.placeholder = a.hint
      if (el.readOnly !== a.locked) el.readOnly = a.locked
      was.value = a.value
      if (!was.composing && el.value !== a.value) el.value = a.value
      const got = a.focus && !was.focus
      was.focus = a.focus
      if (got && document.activeElement !== el) el.focus({ preventScroll: true })
    }
  }
}

async function run() {
  const surface = document.getElementById('surface'), wait = document.getElementById('wait')
  await document.fonts.load('14px BloodInter')

  let ui, send, nav, lay, busy = false, over = false
  // The streams that are open, by tab and number.
  const streams = new Map()
  const draw = () => { if (!over) send() }
  const say = (w, text, bad) => { nav.note(w.tab, text, bad); draw() }
  const show = (w, name, page) => { if (!window.open(addressOf(name, page, w.hero), '_blank')) say(w, 'This browser does not let the page open another one', true) }

  const does = {
    call: w => call(w).then(b => nav.reply(w, true, b), err => nav.reply(w, false, err.message)).then(draw).catch(fail),
    follow: w => {
      const key = `${w.tab}/${w.id}`, stop = new AbortController()
      streams.set(key, stop)
      const live = f => (...x) => { if (!stop.signal.aborted) { f(...x); draw() } }
      follow(w, stop.signal, live(() => nav.streamOpen(w)), live((n, d) => nav.streamEvent(w, n, d)))
        .then(() => '', err => `the stream of ${w.domain} broke: ${err.message}`)
        .then(why => { streams.delete(key); live(() => nav.streamEnd(w, why))() })
        .catch(fail)
    },
    leave: w => { const key = `${w.tab}/${w.id}`; streams.get(key)?.abort(); streams.delete(key) },
    closed: w => { for (const [key, stop] of streams) if (key.startsWith(`${w.tab}/`)) { stop.abort(); streams.delete(key) } },
    copy: w => navigator.clipboard.writeText(w.text).catch(() => say(w, 'This browser does not let the page copy', true)),
    paste: w => navigator.clipboard.readText().then(t => { nav.pasted(w, t); draw() }, () => say(w, 'This browser does not let the page paste', true)),
    save: w => {
      const bytes = w.base64 ? Uint8Array.from(atob(w.text), c => c.charCodeAt(0)) : w.text
      const a = document.createElement('a')
      a.href = URL.createObjectURL(new Blob([bytes]))
      a.download = w.name.replaceAll('/', '_')
      a.click()
      setTimeout(() => URL.revokeObjectURL(a.href), 60000)
    },
    open: w => {
      const to = new URL(w.text, location.href)
      if (['http:', 'https:', 'mailto:'].includes(to.protocol)) window.open(to, '_blank', 'noopener')
      else say(w, `${w.text} cannot be opened from a browser`, true)
    },
    app: w => show(w, w.name, w.text),
    // A page of one app: which program has the other one, only the router knows.
    launch: async w => {
      const id = w.text.split(/[/?]/)[0], page = w.text.slice(id.length).replace(/^\//, '')
      try {
        const got = JSON.parse(await call({ hero: w.hero, service: 'hero_router', domain: 'services', method: 'happ_list', text: '{"req":{"hero":"","kind":"happs2"}}' }))
        if (got.error) throw Error(got.error.message)
        const o = got.result.find(o => o.happ.id === id || o.happ.name === id)
        if (o) show(w, `${o.service}/${o.happ.name}`, page.startsWith('?') ? `main${page}` : page)
        else say(w, `No running program carries ${id} for this Navigator`, true)
      } catch (err) { say(w, err.message, true) }
    },
    choose: w => {
      const field = Object.assign(document.createElement('input'), { type: 'file', accept: w.text, multiple: w.name === 'many' })
      const most = 64000000
      const base64 = f => new Promise((ok, bad) => { const r = new FileReader(); r.onload = () => ok(r.result.slice(r.result.indexOf(',') + 1)); r.onerror = () => bad(r.error); r.readAsDataURL(f) })
      const give = async files => {
        const got = []
        for (const f of files) {
          if (f.size > most) { say(w, `${f.name} is larger than 64 MB, the most that an app can take`, true); continue }
          try { got.push({ name: f.name, data: f.size ? await base64(f) : '' }) } catch (err) { say(w, `Cannot read ${f.name}: ${err.message}`, true) }
        }
        nav.reply(w, true, JSON.stringify(got)); draw()
      }
      field.addEventListener('change', () => give(field.files).catch(fail))
      field.addEventListener('cancel', () => give([]).catch(fail))
      field.click()
    },
    read: w => say(w, 'A page in a browser cannot read files of this computer by their name', true),
    keep: w => keep(w.name, w.text),
    // To the newest of the conversation, when that is drawn.
    bottom: w => requestAnimationFrame(() => requestAnimationFrame(() => {
      const [clientX, clientY] = w.text.split(' ').map(Number)
      surface.dispatchEvent(new WheelEvent('wheel', { clientX, clientY, deltaY: 1e6, bubbles: true, cancelable: true }))
    })),
    theme: w => { root.dataset.theme = w.text },
  }

  // After each frame, answer and moment: what the time does, and what is wanted now.
  function turn() {
    if (busy || over || !nav) return
    busy = true
    try {
      const changed = nav.tick()
      for (const w of nav.wants()) does[w.kind]?.(w)
      const list = nav.areas()
      if (list) lay(list)
      const title = nav.title()
      wait.hidden = !nav.waits()
      // A text that changes anywhere in the page ends what one undo takes back in a field: only when it is another one.
      const [box, words] = wait.hidden ? [document.querySelector('title'), `${title} · Navigator`] : [wait, title]
      if (box.textContent !== words) box.textContent = words
      if (changed) queueMicrotask(draw)
    } catch (err) { over = true; fail(err) } finally { busy = false }
  }

  const stop = await start({
    onOpen(u, s) {
      ui = u; send = s
      nav = bridge(ui)
      nav.start()
      lay = areas(nav, () => draw(), surface)
      const step = ui.step
      ui.step = (...a) => { const f = step(...a); queueMicrotask(turn); return f }
    },
  })
  addEventListener('beforeunload', ev => { if (nav.unsaved()) { ev.preventDefault(); ev.returnValue = '' } })
  addEventListener('pagehide', () => { over = true; for (const s of streams.values()) s.abort() })
  keys(nav, send, surface)
  draw()
  setInterval(turn, 100)
  // For tests, and for a look from the console.
  window.nav = { ui, send, stop }
}

run().catch(fail)
