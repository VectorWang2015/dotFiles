import { spawnSync } from 'node:child_process'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

if (!process.env.DSH_CHECKOUT) throw new Error('Set DSH_CHECKOUT to the built 0.3.0-rc.4 source checkout')
const checkout = resolve(process.env.DSH_CHECKOUT)
const result = spawnSync(process.execPath, [
  '--import', `${checkout}/node_modules/tsx/dist/esm/index.mjs`,
  '--test', fileURLToPath(new URL('./composition.test.mjs', import.meta.url)),
], {
  stdio: 'inherit',
  env: { ...process.env, DSH_CHECKOUT: checkout, TSX_DISABLE_CACHE: "1", TSX_TSCONFIG_PATH: `${checkout}/tsconfig.json` },
})
if (result.error) throw result.error
process.exitCode = result.status ?? 1
