// Generic process reminder, not a router or an authorization boundary.
// Deliberately does not log, inspect, or transmit the prompt.
'use strict';
process.stdin.resume();
process.stdin.on('end', () => {
  process.stdout.write(JSON.stringify({hookSpecificOutput:{
    hookEventName:'UserPromptSubmit',
    additionalContext:'[enterprise-starter] Apply AGENTS.md and the active profile. Evaluate GStack routing using the installed skills; Spec Kit owns specs and tasks. Check risk and the project autonomy level; production, spending, real data, irreversible or public actions and weaker protections need written approval. For bootstrap or simple read-only requests, use the documented exception. Report real checks, not claimed compliance.'
  }}) + '\n');
});
