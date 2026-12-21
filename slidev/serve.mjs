// Serves the built deck and keeps all connected devices on the same slide and click.
// Usage: npm run build && npm run serve   (port: PORT=3030)
import { createReadStream, existsSync, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join, normalize } from 'node:path'

const DIST = join(import.meta.dirname, 'dist')
const PORT = Number(process.env.PORT ?? 3030)
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ico': 'image/x-icon',
}
const clients = new Map() // response -> device id
let last // last position message, replayed to devices that join later

// Rebuild the state from known fields only: whatever is sent here reaches every connected browser.
const num = (v) => {
  if (!Number.isFinite(v))
    throw new TypeError('number expected')
  return v
}
const pick = (v, allowed) => {
  if (!allowed.includes(v))
    throw new TypeError('unexpected value')
  return v
}
function clean({ page, clicks, clicksTotal, timer, cursor, lastUpdate }) {
  return {
    page: num(page),
    clicks: num(clicks),
    clicksTotal: num(clicksTotal),
    timer: {
      status: pick(timer.status, ['stopped', 'running', 'paused']),
      startedAt: num(timer.startedAt),
      pausedAt: num(timer.pausedAt),
      slides: Object.fromEntries(Object.entries(timer.slides).map(([no, { start, end }]) =>
        [num(Number(no)), { start: start && num(start), end: end && num(end) }])),
    },
    cursor: cursor && { x: num(cursor.x), y: num(cursor.y), style: pick(cursor.style, [undefined, 'cursor', 'laser']) },
    lastUpdate: lastUpdate && {
      id: String(lastUpdate.id).slice(0, 200),
      type: pick(lastUpdate.type, ['presenter', 'viewer']),
      time: num(lastUpdate.time),
    },
  }
}

function sync(req, res, id) {
  if (req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' })
    res.write(':ok\n\n')
    if (last)
      res.write(`data: ${last}\n\n`)
    clients.set(res, id)
    req.on('close', () => clients.delete(res))
    return
  }
  // requiring JSON keeps other websites from posting here (the browser would need a CORS preflight)
  if (req.method !== 'POST' || req.headers['content-type'] !== 'application/json')
    return res.writeHead(405).end()
  let body = ''
  req.setEncoding('utf8')
  req.on('data', (chunk) => {
    body += chunk
    if (body.length > 16384)
      req.destroy()
  })
  req.on('end', () => {
    try {
      last = JSON.stringify(clean(JSON.parse(body)))
    }
    catch {
      return res.writeHead(400).end()
    }
    for (const [client, other] of clients) {
      if (other !== id)
        client.write(`data: ${last}\n\n`)
    }
    res.writeHead(204).end()
  })
}

createServer((req, res) => {
  let url, path
  try {
    url = new URL(req.url, 'http://x')
    path = normalize(decodeURIComponent(url.pathname))
  }
  catch {
    return res.writeHead(400).end()
  }
  if (path === '/sync')
    return sync(req, res, url.searchParams.get('id'))
  let file = join(DIST, path)
  if (path.includes('\0') || !existsSync(file) || !statSync(file).isFile()) {
    if (extname(path))
      return res.writeHead(404).end()
    file = join(DIST, 'index.html') // slide URLs such as /11 or /presenter
  }
  res.writeHead(200, {
    'Content-Type': TYPES[extname(file)] ?? 'application/octet-stream',
    'Cache-Control': path.startsWith('/assets/') ? 'max-age=31536000, immutable' : 'no-cache',
  })
  createReadStream(file).pipe(res)
}).listen(PORT, '127.0.0.1', () => console.log(`http://localhost:${PORT}`))

setInterval(() => clients.forEach((_, res) => res.write(':ping\n\n')), 20000) // keeps proxies from closing idle streams
