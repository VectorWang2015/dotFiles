import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { Readable } from 'node:stream'
import { pathToFileURL } from 'node:url'
import { test } from 'node:test'
import { CHECKOUT } from './checkout.mjs'
import { registerRunStatus } from '../dsh/run-status.mjs'

const { Context } = await import('@deepseek-ai/cordis')
const { ConnectionAuthentication, HostConnectionService } = await import(pathToFileURL(`${CHECKOUT}/packages/client/connection/lib/index.js`))

const { default: DeviceHub } = await import(pathToFileURL(`${CHECKOUT}/packages/host/device-hub/lib/index.js`))

test('RC.4 Connection serves the admitted local browser only and releases its status route', async t => {
  const ctx = new Context()
  t.after(() => ctx.fiber.dispose())
  let route
  ctx.provide('webServer', { host: '127.0.0.1', protocol: 'http:', register(r) {
    assert.equal(route, undefined); route = r; return () => { route = undefined }
  } })
  const get = t.mock.fn(() => undefined)
  ctx.provide('sessions', { get })
  // No socket, browser cookie store, API key or login is opened by this fixture.
  const auth = new ConnectionAuthentication(ctx)
  const connection = new HostConnectionService(ctx, [])
  const hub = new DeviceHub(ctx, { browserProfileRecognition: false })
  const browser = connection.createPeer({ principal: { kind: 'owner' } })
  const api = connection.createPeer({ principal: { kind: 'owner' } })
  hub.bindLogin(browser, { id: 'offline', kind: 'desktop', secure: false })
  auth.register({ authenticate: req => ({ 'synthetic-owner': browser, 'api-owner': api })[req.headers.cookie] })
  const fiber = ctx.plugin({ apply: registerRunStatus })
  await fiber
  assert.equal(route.path, '/aris')
  assert.equal(route.auth, 'required')
  async function request(cookie, host = '127.0.0.1') {
    const req = Readable.from([Buffer.from(JSON.stringify({ type: 'client-request', method: 'state', rpcId: 'offline', payload: { sessionId: 'synthetic' } }))])
    Object.assign(req, { url: '/aris/state', method: 'POST', headers: { host, 'content-type': 'application/json', cookie } })
    const res = Object.assign(new EventEmitter(), { chunks: [], writeHead(n) { this.status = n }, write(b) { this.chunks.push(b); return true }, end() {} })
    const admission = ctx.bail('webserver/authorize', {
      headers: req.headers, method: req.method, url: new URL(req.url, `http://${host}`),
    }, route.auth)
    if (admission.kind === 'deny') return { status: admission.status }
    await route.handler(req, res, admission.peer)
    return res
  }
  assert.equal((await request('not-admitted')).status, 401)
  assert.equal((await request('synthetic-owner', 'example.org')).status, 403)
  assert.equal(JSON.parse(Buffer.concat((await request('api-owner')).chunks)).result.error.code, 'FORBIDDEN')
  assert.equal(get.mock.callCount(), 0)
  const accepted = await request('synthetic-owner')
  assert.equal(accepted.status, 200)
  assert.deepEqual(JSON.parse(Buffer.concat(accepted.chunks)).result, { ok: true, value: { artifacts: [] } })
  assert.equal(get.mock.callCount(), 1)
  await fiber.dispose()
  assert.equal(route, undefined)
})
