import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const temp = mkdtempSync(join(tmpdir(), 'creatly-cn-'))
try {
  for (const [branch, domain] of [['dev', 'dev.yuanji.studio'], ['test', 'test.yuanji.studio'], ['main', 'creatly.cn']] as const) {
    const server = branch === 'main' ? 'creatly' : 'creatly-' + branch
    const url = 'https://' + domain + '/api/agent/mcp/v3'
    for (const client of ['doubao', 'qwenwork']) {
      const output = join(temp, branch, client)
      const args = ['scripts/configure-environment.py', branch, '--client', client, '--output', output]
      execFileSync('python3', args)
      execFileSync('python3', args)
      if (branch === 'main')
        assert.throws(() => execFileSync('python3', [...args, '--region', 'global'], { stdio: 'pipe' }))
      if (client === 'doubao') {
        const manifest = JSON.parse(readFileSync(join(output, 'plugin.json'), 'utf8'))
        const mcp = JSON.parse(readFileSync(join(output, 'mcp.json'), 'utf8'))
        assert.deepEqual(mcp.mcpServers, { [server]: { type: 'streamable-http', url } })
        assert.deepEqual(Object.keys(manifest.extensions['com.doubao'].mcpServers), [server])
        assert.match(readFileSync(join(output, 'skills/creatly-canvas/SKILL.md'), 'utf8'), /display_name:/)
      }
      else {
        const zip = join(output, 'creatly-canvas.zip')
        const manifest = JSON.parse(execFileSync('unzip', ['-p', zip, '.claude-plugin/plugin.json'], { encoding: 'utf8' }))
        assert.equal(manifest.name, server + '-canvas')
        const files = execFileSync('unzip', ['-Z1', zip], { encoding: 'utf8' }).split('\n')
        assert.ok(files.includes('skills/creatly-canvas/SKILL.md'))
        assert.ok(files.includes('scripts/upload_file.py'))
        assert.ok(readFileSync(join(output, 'README.md'), 'utf8').includes(url))
      }
    }
  }
}
finally {
  rmSync(temp, { recursive: true, force: true })
}
