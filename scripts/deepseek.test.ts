// Run with Node 26 after scripts/build-deepseek.py.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'

interface Provider {
  list(): Promise<{ candidates: { name: string, resourceBase: { path: string } }[] }>
  get(): Promise<{ content: string }>
}

async function verify(key: string, domain: string, server: string) {
  const dir = mkdtempSync(join(tmpdir(), 'creatly-dsh-'))
  try {
    execFileSync('python3', ['-m', 'zipfile', '-e', 'dist/creatly-canvas-' + key + '.zip', dir])
    const folder = join(dir, 'creatly-canvas')
    const plugin = await import(pathToFileURL(join(folder, 'index.js')).href)
    let provider: Provider | undefined
    let endpoint: string | undefined
    let account: string | undefined
    const scope = {
      effect: (fn: () => void) => fn(),
      mcpAccounts: { register(entry: { server: string }) { account = entry.server } },
      skills: { registerProvider(create: () => Provider) { provider = create() } },
    }
    plugin.apply({
      inject: (_keys: string[], run: (ctx: typeof scope) => void) => run(scope),
      mcpManager: {
        register(id: string, config: { url: string, oauth: { credentialKey: string } }) {
          assert.equal(id, server)
          assert.equal(config.oauth.credentialKey, 'mcp-client/' + server)
          endpoint = config.url
        },
      },
    })
    assert.equal(account, server)
    assert.equal(endpoint, 'https://' + domain + '/api/agent/mcp/v2')
    assert.ok(provider)
    const [skill] = (await provider.list()).candidates
    assert.equal(skill.name, 'creatly-canvas')
    assert.ok(existsSync(join(skill.resourceBase.path, 'references/mcp-execution.md')))
    assert.ok((await provider.get()).content.trim())
    console.log(key, 'passed')
  }
  finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

async function run() {
  await verify('main', 'creatly.cn', 'creatly')
  await verify('main-global', 'creatly.ai', 'creatly-global')
  await verify('dev', 'dev.yuanji.studio', 'creatly-dev')
  await verify('test', 'test.yuanji.studio', 'creatly-test')
}
run()
