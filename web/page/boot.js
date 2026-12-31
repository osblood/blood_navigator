// One happ in a page: `?app=hero_proc/proc`, with `&page=ADDRESS`, `&hero=NAME` and `&theme=dark`. Without `app`: the list.
// The happ runs in surface.wasm and has no network. What it wants comes out as JSON, and is done here.
import { start } from './host.js'
import { EV } from './abi.js'

const query = new URLSearchParams(location.search)
const app = query.get('app') ?? ''
const hero = query.get('hero') ?? 'local'
const dark = query.get('theme') === 'dark'
document.documentElement.dataset.theme = dark ? 'dark' : 'light'

const encoder = new TextEncoder(), decoder = new TextDecoder()
const NAME = /^[A-Za-z0-9_-][A-Za-z0-9_.-]*$/
const good = x => NAME.test(x)

/** A page of another happ, or of this one. */
function addressOf(name, page = '') {
  const q = new URLSearchParams({ app: name })
  if (page) q.set('page', page)
  if (hero !== 'local') q.set('hero', hero)
  if (dark) q.set('theme', 'dark')
  return `?${q}`
}

function fail(err) {
  const box = document.getElementById('error')
  box.hidden = false
  box.textContent = err?.message ?? String(err)
  console.error(err)
}

/** One call through the router: the body of its answer. Throws a text that a person can read. */
async function call(service, domain, method, params) {
  if (!good(service) || !good(domain)) throw Error(`${service}/${domain} is not a service`)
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
async function follow(service, domain, args, signal, opened, event) {
  if (!good(service) || !good(domain)) throw Error(`${service}/${domain} is not a service`)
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

let offers = null
/** The happs that the running programs of this Hero carry. */
function happs() {
  offers ??= call('hero_router', 'services', 'happ_list', '{"req":{"hero":"","kind":"happs2"}}').then(body => {
    const got = JSON.parse(body)
    if (got.error) throw Error(got.error.message)
    return got.result
  })
  offers.catch(() => { offers = null })
  return offers
}

async function list() {
  const all = await happs()
  const main = document.getElementById('list')
  const make = (tag, text, up) => { const x = document.createElement(tag); x.textContent = text; up.append(x); return x }
  make('h1', 'Hero Navigator', main)
  make('p', `${all.length} happs in the programs that run on ${hero === 'local' ? 'this Hero' : hero}.`, main)
  const other = new URL(location.href)
  if (dark) other.searchParams.delete('theme'); else other.searchParams.set('theme', 'dark')
  const turn = make('a', dark ? 'Light theme' : 'Dark theme', main)
  turn.className = 'theme'
  turn.href = other.pathname + other.search
  const ul = make('ul', '', main)
  for (const o of [...all].sort((a, b) => `${a.service}/${a.happ.title}`.localeCompare(`${b.service}/${b.happ.title}`))) {
    const a = make('a', '', make('li', '', ul))
    a.href = location.pathname + addressOf(`${o.service}/${o.happ.name}`)
    make('strong', o.happ.title || o.happ.name, a)
    make('br', '', a)
    make('small', `${o.service} · ${o.happ.line ?? ''}`, a)
  }
  main.hidden = false
}

/** The exports `happ_*`, with their texts as JavaScript has them. */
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
    try { e.happ_take(handle, p, n); return decoder.decode(new Uint8Array(e.memory.buffer, p, n)) } finally { e.blood_free(p, n) }
  }
  return {
    open: (ahead, service, name, page, body) => lend([service, name, page, body], (...t) => e.happ_open(handle, BigInt(Date.now()), BigInt(ahead), dark ? 1 : 0, ...t)),
    note: (text, bad = false) => lend([text], (...t) => e.happ_note(handle, bad ? 1 : 0, ...t)),
    tick: () => !!e.happ_tick(handle, BigInt(Date.now())),
    wants: () => { const n = e.happ_wants(handle) >>> 0; return n ? JSON.parse(taken(n)) : [] },
    reply: (id, ok, body) => lend([body], (...t) => e.happ_reply(handle, BigInt(id), ok ? 1 : 0, ...t)),
    streamOpen: id => e.happ_stream_open(handle, BigInt(id)),
    streamEvent: (id, name, data) => lend([name, data], (...t) => e.happ_stream_event(handle, BigInt(id), ...t)),
    streamEnd: (id, why) => lend([why], (...t) => e.happ_stream_end(handle, BigInt(id), ...t)),
    edits: () => !!e.happ_edits(handle),
    binds: (key, mods) => !!e.happ_binds(handle, key, mods),
    pasted: (key, text) => lend([text], (...t) => e.happ_pasted(handle, BigInt(key), ...t)),
  }
}

// The numbers that Blood has for the keys without a letter: ui_host_abi.h.
const KEYS = {
  Tab: 9, Enter: 13, Escape: 27, Backspace: 127, ArrowUp: 0xF700, ArrowDown: 0xF701, ArrowLeft: 0xF702, ArrowRight: 0xF703,
  Insert: 0xF727, Delete: 0xF728, Home: 0xF729, End: 0xF72B, PageUp: 0xF72C, PageDown: 0xF72D,
}
for (let i = 1; i <= 12; i++) KEYS[`F${i}`] = 0xF703 + i

/** Gives the keys to the happ that host.js of `ui.web` leaves to the browser. */
function keys(happ, send, surface) {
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
    let take = terminal || happ.binds(key, mods)
    if (!take && typing) take = e.key === 'ArrowUp' || e.key === 'ArrowDown'
    // A field of more lines has no <input>: Blood edits it itself. A button takes Enter and Space from the browser.
    else if (!take) take = !main && e.key !== 'Tab' && !(at?.tagName === 'BUTTON' && (e.key === 'Enter' || e.key === ' ') && !happ.edits())
    if (!take && !typing && main && happ.edits() && 'acxzy'.includes(e.key.toLowerCase())) take = true
    if (!take) return
    e.preventDefault()
    e.stopImmediatePropagation()
    // Never both: a letter is a text, unless Ctrl makes a shortcut of it. The space bar is a key.
    const again = e.repeat ? 16 : 0
    if (text && e.key !== ' ') send(EV.text, (e.shiftKey ? 2 : 0) | again, 0, e.key.codePointAt(0))
    else send(EV.key, mods | again, key)
  }, { capture: true })
}

async function run(service, name) {
  const surface = document.createElement('div')
  surface.id = 'surface'
  surface.dataset.captureScroll = 'true'
  surface.innerHTML = '<canvas id="back"></canvas><canvas id="labels"></canvas><div id="access"></div>'
  document.body.append(surface)
  await document.fonts.load('14px BloodInter')

  let ui, send, happ, busy = false, over = false
  const streams = new Map()
  const draw = () => { if (!over) send() }

  const does = {
    call: w => call(w.service, w.domain, w.method, w.text).then(b => happ.reply(w.id, true, b), err => happ.reply(w.id, false, err.message)).then(draw),
    follow: w => {
      const stop = new AbortController()
      streams.set(w.id, stop)
      follow(w.service, w.domain, w.text, stop.signal,
        () => { happ.streamOpen(w.id); draw() }, (n, d) => { if (!stop.signal.aborted) { happ.streamEvent(w.id, n, d); draw() } })
        .then(() => '', err => `the stream of ${w.domain} broke: ${err.message}`)
        .then(why => { streams.delete(w.id); if (!stop.signal.aborted) { happ.streamEnd(w.id, why); draw() } })
        .catch(fail)
    },
    leave: w => { streams.get(w.id)?.abort(); streams.delete(w.id) },
    copy: w => navigator.clipboard.writeText(w.text).catch(() => say('This browser does not let the page copy', true)),
    paste: w => navigator.clipboard.readText().then(t => { happ.pasted(w.id, t); draw() }, () => say('This browser does not let the page paste', true)),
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
      else say(`${w.text} cannot be opened from a browser`, true)
    },
    launch: async w => {
      const [id, page] = [w.text.split(/[/?]/)[0], w.text.slice(w.text.split(/[/?]/)[0].length).replace(/^\//, '')]
      try {
        const o = (await happs()).find(o => o.happ.id === id || o.happ.name === id)
        if (o) window.open(location.pathname + addressOf(`${o.service}/${o.happ.name}`, page.startsWith('?') ? `main${page}` : page), '_blank')
        else say(`No running program carries ${id} for this Navigator`, true)
      } catch (err) { say(err.message, true) }
    },
    read: () => say('A page in a browser cannot read files of this computer by their name', true),
  }
  const say = (text, bad) => { happ.note(text, bad); draw() }

  // After each frame, answer and moment: what the time does to the happ, and what it wants now.
  function turn() {
    if (busy || over || !happ) return
    busy = true
    try {
      const changed = happ.tick()
      for (const w of happ.wants()) does[w.kind]?.(w)
      if (changed) queueMicrotask(draw)
    } catch (err) { over = true; fail(err) } finally { busy = false }
  }

  const stop = await start({
    onOpen(u, s) {
      ui = u; send = s
      const step = ui.step
      ui.step = (...a) => { const f = step(...a); queueMicrotask(turn); return f }
    },
  })
  happ = bridge(ui)
  addEventListener('pagehide', () => { over = true; for (const s of streams.values()) s.abort() })

  const body = await call('hero_router', 'services', 'metadata_pack', JSON.stringify({ req: { hero: '', service } }))
  if (!happ.open(-60 * new Date().getTimezoneOffset(), service, name, query.get('page') ?? '', body)) { draw(); return }
  keys(happ, send, surface)
  document.title = `${name} · ${service}`
  draw()
  setInterval(turn, 100)
  // For tests, and for a look from the console.
  window.happ = { ui, send, stop }
}

const [service, name] = app.split('/')
if (!app) list().catch(fail)
else if (!good(service) || !good(name ?? '') || !good(hero)) fail(Error(`${app} is not <service>/<happ>`))
else run(service, name).catch(fail)
