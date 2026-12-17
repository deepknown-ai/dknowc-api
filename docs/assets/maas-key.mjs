#!/usr/bin/env node
// Local-only helper. No registration, network, command-line secret, or Key output.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

export function keyFile(env = process.env, platform = process.platform, home = os.homedir()) {
  return path.join(platform === 'win32' ? (env.APPDATA || home) :
    (env.XDG_CONFIG_HOME || path.join(home, '.config')), 'dknowc', 'api_key');
}
export function validKey(value) { return /^sk-[A-Za-z0-9_-]{16,}$/.test(String(value || '').trim()); }
function rejectLink(file) {
  try {
    if (fs.lstatSync(file).isSymbolicLink()) throw new Error('UNSAFE_PATH');
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
}
export function saveKey(value, file = keyFile()) {
  const key = String(value || '').trim();
  if (!validKey(key)) throw new Error('INVALID_KEY');
  return writePrivateFile(file, key + '\n');
}

export function writePrivateFile(file, content) {
  const dir = path.dirname(file);
  rejectLink(dir); rejectLink(file);
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  if (process.platform === 'win32') {
    const sid = execFileSync('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command',
      '[Security.Principal.WindowsIdentity]::GetCurrent().User.Value'], { windowsHide: true, encoding: 'utf8' }).trim();
    if (!/^S-1-[0-9-]+$/.test(sid)) throw new Error('ACL_ID_FAILED');
    execFileSync('icacls.exe', [dir, '/inheritance:r', '/grant:r',
      '*' + sid + ':(OI)(CI)F', '*S-1-5-18:(OI)(CI)F'], { windowsHide: true, stdio: 'pipe' });
  } else fs.chmodSync(dir, 0o700);
  const temporary = path.join(dir, '.api_key-' + crypto.randomBytes(12).toString('hex'));
  try {
    fs.writeFileSync(temporary, content, { encoding: 'utf8', mode: 0o600, flag: 'wx' });
    rejectLink(file);
    fs.renameSync(temporary, file);
  } finally { if (fs.existsSync(temporary)) fs.unlinkSync(temporary); }
  return file;
}
export function check(env = process.env, file = keyFile(env)) {
  if (validKey(env.DKNOWC_API_KEY)) return { configured: true, source: 'environment' };
  rejectLink(file);
  if (!fs.existsSync(file) || fs.statSync(file).size > 4096) return { configured: false };
  return { configured: validKey(fs.readFileSync(file, 'utf8')), source: 'private-file' };
}
async function main() {
  try {
    const [command, ...args] = process.argv.slice(2);
    if (args.length) throw new Error('NO_SECRET_ARGUMENTS');
    if (command === 'check') { console.log(JSON.stringify(check())); return; }
    if (command !== 'save-key' || process.stdin.isTTY) throw new Error('USE_CHECK_OR_STDIN_SAVE_KEY');
    let input = '';
    for await (const chunk of process.stdin) {
      input += chunk.toString('utf8');
      if (Buffer.byteLength(input) > 4096) throw new Error('INPUT_TOO_LARGE');
    }
    const file = saveKey(input);
    console.log(JSON.stringify({ configured: true, keyPath: file }));
  } catch (_) {
    console.error(JSON.stringify({ configured: false, error: '配置失败：检查私有路径、密钥格式或文件权限；禁止用命令参数传密钥' }));
    process.exitCode = 1;
  }
}
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) await main();
