#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

function usage() {
	console.error("Usage: node check-plan.mjs --openspec <change-dir> | --file <plan.md>");
	process.exit(2);
}

const args = process.argv.slice(2);
if (args.length !== 2 || (args[0] !== "--openspec" && args[0] !== "--file")) {
	usage();
}

const mode = args[0];
const target = args[1];
const problems = [];

function fail(location, message) {
	problems.push(`${location}: ${message}`);
}

function readLines(filePath) {
	if (!fs.existsSync(filePath)) {
		fail(filePath, "file does not exist");
		return null;
	}
	return fs.readFileSync(filePath, "utf8").split(/\r?\n/);
}

function findHeadingBody(lines, headingRegex) {
	const idx = lines.findIndex((l) => headingRegex.test(l.trim()));
	if (idx === -1) return null;
	const level = lines[idx].match(/^#+/)[0].length;
	const body = [];
	for (let i = idx + 1; i < lines.length; i++) {
		const m = lines[i].match(/^(#+)\s/);
		if (m && m[1].length <= level) break;
		body.push({ line: i + 1, text: lines[i] });
	}
	return { startLine: idx + 1, body };
}

function hasNonEmptyText(entries) {
	return entries.some((e) => e.text.trim().length > 0 && !e.text.trim().startsWith("<!--"));
}

function validateSlices(filePath, sliceSections) {
	if (sliceSections.length === 0) {
		fail(filePath, "must contain at least one Slice section (e.g. '## 1. ...')");
		return;
	}

	let foundFirstActive = false;
	for (const slice of sliceSections) {
		const isDone =
			slice.body.some((e) => /^\s*- \[x\]/i.test(e.text)) &&
			!slice.body.some((e) => /^\s*- \[ \]/.test(e.text));
		const isOutline = /\[outline\]|\(outline\)|^\s*outline\s*:/im.test(
			[slice.heading, ...slice.body.map((b) => b.text)].join("\n"),
		);
		const isActive = !isDone && (!isOutline || !foundFirstActive);
		if (!isDone && !foundFirstActive) {
			foundFirstActive = true;
		}

		const verIdx = slice.body.findIndex((e) => /^\s*\*\*Verification:\*\*/.test(e.text));
		if (verIdx === -1) {
			fail(`${filePath}:${slice.startLine}`, `Slice '${slice.heading}' must include a '**Verification:**' block`);
			continue;
		}

		const verBlock = slice.body.slice(verIdx).map((e) => e.text).join("\n");
		const verContent = verBlock.replace(/^\s*\*\*Verification:\*\*\s*/, "").trim();
		if (!verContent) {
			fail(`${filePath}:${slice.body[verIdx].line}`, `Slice '${slice.heading}' has an empty '**Verification:**' block`);
			continue;
		}

		if (isActive) {
			const unitMatch = verBlock.match(/Verify,\s*unit\.([^\n]*)/i);
			const liveMatch = verBlock.match(/Verify,\s*live\.([^\n]*)/i);
			if (!unitMatch || !unitMatch[1].trim()) {
				fail(
					`${filePath}:${slice.body[verIdx].line}`,
					`active Slice '${slice.heading}' must include non-empty 'Verify, unit.'`,
				);
			}
			if (!liveMatch || !liveMatch[1].trim()) {
				fail(
					`${filePath}:${slice.body[verIdx].line}`,
					`active Slice '${slice.heading}' must include non-empty 'Verify, live.' (or 'n/a: <reason>')`,
				);
			}
			if (/\bmanually verify\b|\bmanual check\b/i.test(verContent) && !/`[^`]+`/.test(verContent)) {
				fail(
					`${filePath}:${slice.body[verIdx].line}`,
					`active Slice '${slice.heading}' verification cannot rely on manual check alone without a runnable command`,
				);
			}
		}
	}
}

function extractSlices(lines, headingPattern) {
	const slices = [];
	for (let i = 0; i < lines.length; i++) {
		if (headingPattern.test(lines[i].trim())) {
			const level = lines[i].match(/^#+/)[0].length;
			const body = [];
			let j = i + 1;
			for (; j < lines.length; j++) {
				const m = lines[j].match(/^(#+)\s/);
				if (m && m[1].length <= level) break;
				body.push({ line: j + 1, text: lines[j] });
			}
			slices.push({ heading: lines[i].trim(), startLine: i + 1, body });
			i = j - 1;
		}
	}
	return slices;
}

if (mode === "--openspec") {
	const designPath = path.join(target, "design.md");
	const tasksPath = path.join(target, "tasks.md");
	const specsDir = path.join(target, "specs");

	const designLines = readLines(designPath);
	if (designLines) {
		const seams = findHeadingBody(designLines, /^##\s+Seams\b/i);
		if (!seams || !hasNonEmptyText(seams.body)) {
			fail(designPath, "must contain a non-empty '## Seams' section");
		}
	}

	if (!fs.existsSync(specsDir) || !fs.statSync(specsDir).isDirectory()) {
		fail(specsDir, "specs directory does not exist");
	} else {
		const specFiles = [];
		const walk = (dir) => {
			for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
				const full = path.join(dir, entry.name);
				if (entry.isDirectory()) walk(full);
				else if (entry.name.endsWith(".md")) specFiles.push(full);
			}
		};
		walk(specsDir);
		const hasScenario = specFiles.some((f) => /^####\s+Scenario:/m.test(fs.readFileSync(f, "utf8")));
		if (!hasScenario) {
			fail(specsDir, "specs/ must contain at least one '#### Scenario:' block");
		}
	}

	const tasksLines = readLines(tasksPath);
	if (tasksLines) {
		const slices = extractSlices(tasksLines, /^##\s+\d+\./);
		validateSlices(tasksPath, slices);
	}
} else {
	const planLines = readLines(target);
	if (planLines) {
		const seams = findHeadingBody(planLines, /^#{2,3}\s+Seams\b/i);
		if (!seams || !hasNonEmptyText(seams.body)) {
			fail(target, "must contain a non-empty '## Seams' (or '### Seams') section");
		}
		const hasCriteria =
			/^####\s+Scenario:/m.test(planLines.join("\n")) ||
			Boolean(findHeadingBody(planLines, /^#{2,3}\s+(Acceptance criteria|Done means)\b/i));
		if (!hasCriteria) {
			fail(target, "must contain acceptance criteria ('## Acceptance criteria', '## Done means', or '#### Scenario:')");
		}
		const slices = extractSlices(planLines, /^#{2,3}\s+\d+\./);
		validateSlices(target, slices);
	}
}

if (problems.length > 0) {
	for (const p of problems) {
		console.error(p);
	}
	process.exit(1);
}

console.log(`OK: Plan contract verified (${mode} ${target})`);
