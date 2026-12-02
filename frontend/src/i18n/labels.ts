// Words the app repeats in many places. Translate the value with t() when showing it.
import { tk } from './translate'

export const SEVERITY_LABEL: Record<string, string> = {
  critical: tk('Critical'), high: tk('High'), medium: tk('Medium'), low: tk('Low'), info: tk('Info'),
}

export const STATUS_LABEL: Record<string, string> = {
  OPEN: tk('Open'), IN_PROGRESS: tk('In progress'), RESOLVED: tk('Fixed'), FALSE_POSITIVE: tk('Not a problem'), REOPENED: tk('Reopened'),
}

export const ROLE_LABEL: Record<string, string> = {
  OWNER: tk('Owner'), ADMIN: tk('Admin'), DEVELOPER: tk('Developer'), VIEWER: tk('Viewer'),
}

export const labelFor = (map: Record<string, string>, key: string) => map[key] ?? map[key?.toLowerCase()] ?? map[key?.toUpperCase()] ?? key
