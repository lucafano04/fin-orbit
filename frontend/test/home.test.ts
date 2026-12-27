import { describe, expect, it } from 'vitest'
import insurance from '../src/features/insurance/routes'
import signals from '../src/features/signals/routes'
import { areas } from '../src/pages/home-areas'

const paths = (routes: { path: string }[]) => routes.map((route) => route.path)

describe('home page', () => {
  it('belongs to no area: it is the choice between them', () => {
    expect(paths([...signals, ...insurance])).not.toContain('/')
  })

  it('offers Asteroids and Investments, each leading to a page of its own area', () => {
    expect(areas.map((area) => area.label)).toEqual(['Asteroids Insurance', 'Investments'])
    const [asteroids, investments] = areas
    expect(paths(insurance)).toContain(asteroids?.to)
    expect(paths(signals)).toContain(investments?.to)
  })
})
