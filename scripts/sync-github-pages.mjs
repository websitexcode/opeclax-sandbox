#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { cp, mkdir, readdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import process from "node:process";

const projectRoot = process.cwd();
const outputDir = path.join(projectRoot, "dist", "public");
const pagesDir = path.join(projectRoot, "docs");
const checkOnly = process.argv.includes("--check");
const skipBuild = process.argv.includes("--no-build");

async function listFiles(directory, prefix = "") {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const relative = path.join(prefix, entry.name);
    if (entry.isDirectory()) files.push(...await listFiles(path.join(directory, entry.name), relative));
    else files.push(relative);
  }
  return files.sort();
}

async function sameFile(left, right) {
  try {
    const [leftStat, rightStat] = await Promise.all([stat(left), stat(right)]);
    if (!leftStat.isFile() || !rightStat.isFile() || leftStat.size !== rightStat.size) return false;
    const [leftData, rightData] = await Promise.all([readFile(left), readFile(right)]);
    return leftData.equals(rightData);
  } catch {
    return false;
  }
}

async function compareDirectories(source, destination) {
  const sourceFiles = await listFiles(source);
  const destinationFiles = (await listFiles(destination).catch(() => [])).filter((relative) => relative !== ".nojekyll");
  const sourceSet = new Set(sourceFiles);
  const destinationSet = new Set(destinationFiles);
  const changed = [];

  for (const relative of sourceFiles) {
    if (!(await sameFile(path.join(source, relative), path.join(destination, relative)))) changed.push(`updated: ${relative}`);
  }
  for (const relative of destinationFiles) {
    if (!sourceSet.has(relative)) changed.push(`extra: ${relative}`);
  }
  return changed;
}

if (!skipBuild) {
  console.log("[pages] Building static application...");
  execFileSync("pnpm", ["build:static"], { cwd: projectRoot, stdio: "inherit" });
}

const indexFile = path.join(outputDir, "index.html");
try { await stat(indexFile); } catch {
  console.error(`[pages] Missing build output: ${indexFile}`);
  process.exit(1);
}

if (checkOnly) {
  const differences = await compareDirectories(outputDir, pagesDir);
  if (differences.length) {
    console.error("[pages] docs/ is out of sync with dist/public/:");
    for (const difference of differences) console.error(`  - ${difference}`);
    process.exit(1);
  }
  console.log("[pages] docs/ is synchronized with dist/public/.");
  process.exit(0);
}

await rm(pagesDir, { recursive: true, force: true });
await mkdir(pagesDir, { recursive: true });
await cp(outputDir, pagesDir, { recursive: true });
await writeFile(path.join(pagesDir, ".nojekyll"), "", "utf8");
console.log(`[pages] Synchronized ${outputDir} -> ${pagesDir}`);
console.log("[pages] Review the generated files, then commit and push them to main.");
