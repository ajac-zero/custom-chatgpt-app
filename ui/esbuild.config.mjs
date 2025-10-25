import { build } from "esbuild";
import { readdir } from "node:fs/promises";
import { join } from "node:path";
import tailwindPlugin from "esbuild-plugin-tailwindcss";
const componentsDir = "src/components";

const resolveEntryPoints = async () => {
  try {
    const entries = await readdir(componentsDir, { withFileTypes: true });

    return entries
      .filter((entry) => entry.isFile() && entry.name.endsWith(".tsx"))
      .map((entry) => join(componentsDir, entry.name))
      .sort((a, b) => a.localeCompare(b));
  } catch (error) {
    if (
      error &&
      typeof error === "object" &&
      "code" in error &&
      error.code === "ENOENT"
    ) {
      return [];
    }

    throw error;
  }
};

const entryPoints = await resolveEntryPoints();

if (!entryPoints.length) {
  console.warn(`No component entry points found in ${componentsDir}`);
  process.exit(0);
}

try {
  await build({
    entryPoints,
    bundle: true,
    format: "esm",
    outdir: "dist",
    outbase: componentsDir,
    entryNames: "[name]",
    conditions: ["style", "module", "browser", "default"],
    plugins: [tailwindPlugin()],
    loader: {
      ".css": "css",
      ".png": "dataurl",
      ".svg": "dataurl",
    },
  });
} catch (error) {
  console.error(error);
  process.exitCode = 1;
}
