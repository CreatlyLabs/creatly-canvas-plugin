import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const manifest = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8'))
export const name = manifest.name
export const inject = ['mcpManager']
const server = manifest.creatly.server
const directory = new URL('./plugins/creatly-canvas/skills/creatly-canvas/', import.meta.url)
const file = new URL('SKILL.md', directory)
const text = (zh, en) => ({ zh, en })
const connect = text('连接 Creatly', 'Connect Creatly')
const connected = text('已连接 Creatly', 'Connected to Creatly')
const copy = {
  title: text('Creatly 账号', 'Creatly account'),
  connect,
  activation: { title: connect, body: text('登录并选择创作空间。', 'Sign in and choose your workspace.') },
  detail: {
    disconnected: text('请连接账号以使用画布。', 'Connect your account to use the canvas.'),
    waitingBrowser: text('请在浏览器中完成授权。', 'Finish authorization in your browser.'),
    authorizing: text('正在授权', 'Authorizing'),
    connecting: text('正在连接', 'Connecting'),
    connected,
    rejected: text('授权已失效，请重新连接。', 'Authorization expired. Reconnect to continue.'),
    scope: text('权限不足，请重新授权。', 'Missing permissions. Authorize again.'),
  },
  signOut: {
    title: text('退出 Creatly？', 'Sign out of Creatly?'),
    body: text('将清除此设备保存的授权。', 'This removes the saved authorization on this device.'),
  },
  notice: { connected, signedOut: text('已退出 Creatly', 'Signed out of Creatly') },
}

export function apply(ctx) {
  ctx.mcpManager.register(server, {
    transport: 'streamable-http',
    url: manifest.creatly.url,
    oauth: { credentialKey: 'mcp-client/' + server },
    toolLoading: 'on-demand',
  })
  ctx.inject(['mcpAccounts'], (scope) => {
    scope.effect(() => scope.mcpAccounts.register({ server, packageName: name, copy }), 'Creatly account')
  })
  ctx.inject(['skills'], (scope) => {
    const summary = {
      name: 'creatly-canvas',
      description: manifest.creatly.skillDescription,
      invocation: { modelInvocable: true, userInvocable: true },
      provider: name,
      source: 'bundled',
      resourceBase: { kind: 'directory', path: fileURLToPath(directory).replaceAll('\\', '/') },
    }
    scope.skills.registerProvider(() => ({
      name,
      async list() {
        return { complete: true, candidates: [{ ...summary, rank: 600, locator: fileURLToPath(file) }] }
      },
      async get() {
        return { ...summary, content: readFileSync(file, 'utf8').replace(/^---\n[\s\S]*?\n---\n/, '') }
      },
    }))
  })
}
