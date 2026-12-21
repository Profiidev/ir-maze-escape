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
const states = new Map() // state key -> last message, replayed to devices that join later

function sync(req, res, id) {
  if (req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' })
    res.write(':ok\n\n')
    for (const msg of states.values())
      res.write(`data: ${msg}\n\n`)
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
    if (body.length > 1e6)
      req.destroy()
  })
  req.on('end', () => {
    let msg
    try {
      msg = JSON.parse(body)
    }
    catch {}
    if (typeof msg?.key !== 'string' || typeof msg.state !== 'object' || !msg.state)
      return res.writeHead(400).end()
    const line = JSON.stringify({ key: msg.key, state: msg.state })
    states.set(msg.key, line)
    for (const [client, other] of clients) {
      if (other !== id)
        client.write(`data: ${line}\n\n`)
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
