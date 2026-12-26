// Adds coding-rules.md as context for the hook event named in argv[2].
// The rules are adapted from ponytail (MIT); see THIRD_PARTY_NOTICES.md.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import process from 'node:process'

const rules = readFileSync(join(import.meta.dirname, 'coding-rules.md'), 'utf8')
process.stdout.write(
  JSON.stringify({ hookSpecificOutput: { hookEventName: process.argv[2], additionalContext: rules } }),
)
