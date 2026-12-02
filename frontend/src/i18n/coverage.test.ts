// Guards the Arabic UI: every text shown with t() or tk() must have an Arabic
// translation, and translations must keep the same {placeholders}.
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { arabic } from './ar/index'
import { findKeys } from './findKeys'
import { fill, translate } from './translate'

const SRC = join(__dirname, '..')

function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name)
    if (statSync(path).isDirectory()) return name === 'ar' ? [] : sourceFiles(path)
    return /\.tsx?$/.test(name) && !name.endsWith('.test.ts') ? [path] : []
  })
}

const used = [...new Set(sourceFiles(SRC).flatMap((file) => findKeys(readFileSync(file, 'utf8'))))]
const placeholders = (text: string) => [...text.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort()

describe('Arabic translations', () => {
  it('finds the texts the app shows', () => {
    expect(used.length).toBeGreaterThan(300)
  })

  it('has Arabic for every text on screen', () => {
    const missing = used.filter((key) => !(key in arabic))
    expect(missing).toEqual([])
  })

  it('only passes plain text or a known label to t(), so the checker can see it', () => {
    const risky = sourceFiles(SRC).flatMap((file) => [...readFileSync(file, 'utf8').matchAll(/\bt\((?:(?!\s*['"])[^)]*\?\s*['"]|\s*`)/g)].map((m) => `${file}: ${m[0]}`))
    expect(risky).toEqual([])
  })

  it('keeps the same {placeholders} in every translation', () => {
    const broken = Object.entries(arabic).filter(([en, ar]) => placeholders(en).join() !== placeholders(ar).join())
    expect(broken).toEqual([])
  })

  it('falls back to English for unknown text and fills values', () => {
    expect(translate(arabic, 'ar', 'Some brand new text')).toBe('Some brand new text')
    expect(translate(arabic, 'ar', 'Line {line}', { line: 7 })).toBe('السطر 7')
    expect(fill('Hi {name}', { name: 'Sara' })).toBe('Hi Sara')
  })
})
