import { describe, expect, it } from 'vitest'
import { LANGUAGES, SAMPLES } from './samples'

describe('scanner samples', () => {
  it('has a sample and a file name for every language', () => {
    for (const lang of LANGUAGES) {
      expect(SAMPLES[lang.id].length).toBeGreaterThan(50)
      expect(lang.file).toMatch(/\.(py|js|ts)$|^Dockerfile$/)
    }
  })
})
