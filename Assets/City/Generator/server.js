// Tiny static server for the browser preview: `npm start`, then open http://127.0.0.1:5173
// Serves only this folder (index.html, src/, node_modules/three) and only on this PC.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = fileURLToPath(new URL(".", import.meta.url));
const PORT = Number(process.env.PORT) || 5173;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css" };

createServer(async (req, res) => {
	const path = decodeURIComponent(new URL(req.url, "http://x").pathname);
	const file = normalize(join(ROOT, path === "/" ? "index.html" : path));
	if (!file.startsWith(ROOT) || file.includes(`${sep}.`)) {
		res.writeHead(403).end();
		return;
	}
	try {
		const body = await readFile(file);
		res.writeHead(200, { "Content-Type": TYPES[extname(file)] ?? "application/octet-stream" }).end(body);
	} catch {
		res.writeHead(404).end("not found");
	}
}).listen(PORT, "127.0.0.1", () => console.log(`Preview: http://127.0.0.1:${PORT}`));
