// Prépare un conteneur cloud neuf. Sur un poste de travail, ne fait rien : seule la personne y lance prepare.sh.
'use strict';
if (process.env.CLAUDE_CODE_REMOTE !== 'true') process.exit(0);
const {spawnSync} = require('node:child_process');
const path = require('node:path');
const run = spawnSync('bash', ['scripts/agent/prepare.sh', '--tools'], {
  cwd: path.join(__dirname, '..', '..'), encoding: 'utf8', timeout: 570000, stdio: ['ignore', 'pipe', 'pipe'],
});
const report = [run.stdout, run.stderr, run.error && run.error.message].filter(Boolean).join('\n').trim();
process.stdout.write(JSON.stringify({hookSpecificOutput: {
  hookEventName: 'SessionStart',
  // Les skills installés à l'instant ne sont visibles qu'après une nouvelle lecture du dossier.
  reloadSkills: true,
  additionalContext: `[starter] Préparation de la session (scripts/agent/prepare.sh --tools)\n${report.slice(-6000)}`,
}}) + '\n');
