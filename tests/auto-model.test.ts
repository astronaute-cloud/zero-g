import { expect, mock, test } from 'claude-code/testing'
import type { EngineInterface, On } from 'claude-code'

type World = { on: On; sort?: string; tokens?: number; store?: Record<string, unknown> }

// Stands in for the engine: every request's model is written to `ran`.
function engine({ on, sort, tokens = 1000, store = { isOn: true } }: World) {
  const ran: string[] = []
  const world = { ran, sort, tokens }
  mock.store(on, store)
  on('session.id', () => ({ value: 's1' }))
  on('session.usage', () => ({
    value: { startedAt: 0, context: { tokens: world.tokens, window: 200_000 }, rateLimits: [] },
  }))
  on('ui.status', () => ({ value: undefined }))
  on('model.complete', () => {
    const usage = { input_tokens: 1, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0 }
    return {
      value: world.sort === undefined
        ? { isAnswered: false, reason: 'aborted', usage }
        : { isAnswered: true, text: world.sort, usage },
    }
  })
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('tool.call', () => ({ result: {} }))
  on('turn.step', async function* (_, e) {
    ran.push(e.model)
    return {
      turnId: e.turnId, index: e.index, answer: '', toolUses: [], stopReason: 'end_turn',
      usage: { model: e.model, input_tokens: 1, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0 },
    }
  })
  return world
}

let count = 0
async function ask($: EngineInterface, model: string, text = 'hi') {
  const turnId = `t${++count}`
  await $.turn.start({ text, turnId })
  await step($, turnId, model)
  return turnId
}
async function step($: EngineInterface, turnId: string, model: string, agentId?: string) {
  const stream = $.turn.step({ turnId, index: 0, model, messageCount: 1, ...(agentId ? { agentId } : {}) })
  for await (const _ of stream) void _
}

const OPUS = 'claude-opus-5-5[1m]'

test('each kind runs on its model, and opus keeps the exact choice', async ($, on) => {
  const world = engine({ on, sort: 'quick' })
  await ask($, OPUS)
  world.sort = 'question'
  await ask($, OPUS)
  world.sort = 'code'
  await ask($, OPUS)
  world.sort = 'followup'
  await ask($, OPUS, 'yes')
  expect(world.ran).toEqual(['haiku', 'sonnet', OPUS, OPUS])
})

test('off changes nothing', async ($, on) => {
  const world = engine({ on, sort: 'quick', store: {} })
  await ask($, OPUS)
  expect(world.ran).toEqual([OPUS])
})

test('a failed sort and a long conversation keep the own model', async ($, on) => {
  const world = engine({ on })
  await ask($, OPUS)
  world.sort = 'quick'
  world.tokens = 150_000
  await ask($, OPUS)
  expect(world.ran).toEqual([OPUS, OPUS])
})

test('editing moves the rest of the turn to the code model', async ($, on) => {
  const world = engine({ on, sort: 'question' })
  const id = await ask($, 'claude-sonnet-5-5')
  await $.tool.call({ tool: 'Edit', file_path: '/a', old_string: 'a', new_string: 'b' })
  await step($, id, 'claude-sonnet-5-5')
  expect(world.ran).toEqual(['claude-sonnet-5-5', 'opus'])
})

test('subagents and an engine fallback are left alone', async ($, on) => {
  const world = engine({ on, sort: 'quick' })
  const id = await ask($, OPUS)
  await step($, id, 'claude-sonnet-5-5', 'agent-1')
  await step($, id, 'claude-sonnet-5-5')
  expect(world.ran).toEqual(['haiku', 'claude-sonnet-5-5', 'claude-sonnet-5-5'])
})

test('a resumed session goes back to the own model once off', async ($, on) => {
  const trails = [{ id: 's1', own: OPUS, routed: 'claude-haiku-5-5' }]
  const world = engine({ on, store: { isOn: false, trails } })
  await ask($, 'claude-haiku-5-5')
  // The person then picks another model with /model.
  await ask($, 'claude-sonnet-5-5')
  expect(world.ran).toEqual([OPUS, 'claude-sonnet-5-5'])
})
