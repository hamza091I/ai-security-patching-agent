// Finds every text passed to t('...') or tk('...') in the source code.
// Used by the test that makes sure nothing shows up untranslated.
const PATTERN = /\bt[k]?\(\s*(['"])((?:\\.|(?!\1).)*?)\1/g

export function findKeys(source: string): string[] {
  const keys: string[] = []
  for (const match of source.matchAll(PATTERN)) keys.push(match[2].replace(/\\(['"])/g, '$1'))
  return keys
}
