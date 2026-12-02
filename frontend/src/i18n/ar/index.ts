// The full English -> Arabic dictionary, split into files so each stays small.
import { screensAtoH } from './screensAtoH'
import { screensHtoS } from './screensHtoS'
import { screensStoZ } from './screensStoZ'
import { serverMessages } from './serverMessages'

export const arabic: Record<string, string> = { ...serverMessages, ...screensAtoH, ...screensHtoS, ...screensStoZ }
