import AjvModule from 'ajv'
import addFormatsModule from 'ajv-formats'
import { expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import type { Clients } from '../src/types/clients.ts'

// What the course asks of the API docs: clearly defined JSON structures WITH representative examples.
// Every JSON request body and every 2xx JSON response of the OpenAPI spec carries a complete example (error responses
// may have one too), and each example is valid for its own schema, so the documentation cannot drift from the code.
// both packages are CommonJS with `export default` typings: under nodenext the class/function is their `.default`
const Ajv = AjvModule.default
const addFormats = addFormatsModule.default
const ajv = new Ajv({ strict: false, allErrors: true }) // `nullable` and `example` come from OpenAPI, not from JSON Schema
addFormats(ajv)

it('every JSON request body and 2xx response has a complete example that is valid for its schema', async () => {
  const app = await buildApp({ clients: {} as Clients })
  await app.ready()
  const spec = JSON.parse(JSON.stringify(app.swagger()))
  const problems: string[] = []
  let checked = 0
  for (const [path, item] of Object.entries<any>(spec.paths)) {
    for (const [method, op] of Object.entries<any>(item)) {
      const candidates: { where: string; schema: any; mandatory: boolean }[] = []
      const body = op.requestBody?.content?.['application/json']?.schema
      if (body) candidates.push({ where: `${method.toUpperCase()} ${path} request body`, schema: body, mandatory: true })
      for (const [code, r] of Object.entries<any>(op.responses ?? {})) {
        const schema = r.content?.['application/json']?.schema
        if (schema) candidates.push({ where: `${method.toUpperCase()} ${path} -> ${code}`, schema, mandatory: code.startsWith('2') })
      }
      for (const { where, schema, mandatory } of candidates) {
        if (!('example' in schema)) {
          if (mandatory) problems.push(`${where}: no example`)
          continue
        }
        checked++
        const validate = ajv.compile(schema)
        if (!validate(schema.example)) problems.push(`${where}: ${ajv.errorsText(validate.errors)}`)
      }
    }
  }
  expect(problems).toEqual([])
  expect(checked).toBeGreaterThan(0)
})
