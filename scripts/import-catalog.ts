/** The importer uses Python's standard library: no credentials or fetched code execution. */
import { spawnSync } from 'node:child_process';
const result = spawnSync('python3', ['scripts/import_catalog.py', ...process.argv.slice(2)], { stdio: 'inherit' });
process.exit(result.status ?? 1);
