// Starter files for each language. Each one has real, findable vulnerabilities
// so a new user sees the engines and the patch view straight away.
export type Language = 'python' | 'javascript' | 'typescript' | 'iac'

export const LANGUAGES: { id: Language; label: string; file: string; color: string; engines: string }[] = [
  { id: 'python', label: 'Python', file: 'orders.py', color: '#6f9bd1', engines: 'AST, Bandit, secrets' },
  { id: 'javascript', label: 'JavaScript', file: 'server.js', color: '#d6b453', engines: 'JS rules, catalog' },
  { id: 'typescript', label: 'TypeScript', file: 'profile.ts', color: '#7aa7e0', engines: 'TS rules, catalog' },
  { id: 'iac', label: 'IaC / Docker', file: 'Dockerfile', color: '#5fb49a', engines: 'IaC, containers' },
]

export const SAMPLES: Record<Language, string> = {
  python: `import os
import pickle
import hashlib
import requests

API_TOKEN = "sk_live_51HxQb2eZvKYlo2C8a9f"


def load_cart(raw_cookie):
    return pickle.loads(raw_cookie)


def find_order(db, order_id):
    return db.execute("SELECT * FROM orders WHERE id = " + order_id)


def export_report(filename):
    os.system("tar -czf /tmp/report.tgz " + filename)


def fingerprint(password):
    return hashlib.md5(password.encode()).hexdigest()


def fetch_invoice(url):
    return requests.get(url, verify=False)


def apply_discount(expression):
    return eval(expression)
`,
  javascript: `const express = require("express");
const { exec } = require("child_process");
const app = express();

const apiKey = "AKIAIOSFODNN7EXAMPLE";

app.get("/search", (req, res) => {
  document.getElementById("results").innerHTML = req.query.q;
  res.send("ok");
});

app.get("/ping", (req, res) => {
  exec("ping -c 1 " + req.query.host, (err, out) => res.send(out));
});

app.get("/calc", (req, res) => {
  res.send(String(eval(req.query.expr)));
});

app.get("/go", (req, res) => {
  res.redirect(req.query.next);
});
`,
  typescript: `import { Request, Response } from "express";

const jwtSecret: string = "super-secret-signing-key";

export function renderBio(el: HTMLElement, bio: string): void {
  el.innerHTML = bio;
}

export async function getUser(db: any, req: Request, res: Response) {
  const rows = await db.query(\`SELECT * FROM users WHERE id = \${req.params.id}\`);
  res.json(rows);
}

export function runFormula(formula: string): number {
  return eval(formula);
}

export function merge(target: any, req: Request) {
  return Object.assign(target, req.body);
}
`,
  iac: `FROM node:22
USER root
RUN curl -fsSL https://get.example.com/install.sh | sh
ENV DB_PASSWORD="hunter2-production"
EXPOSE 22
CMD ["node", "server.js"]
`,
}
