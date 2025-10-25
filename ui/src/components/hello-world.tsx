import "@/styles/globals.css"; // Make sure to import the global css file so it is included in the bundle
import { createRoot } from "react-dom/client";

function HelloWorld() {
  return (
    <section className="p-6 rounded-lg border border-dashed border-slate-300 bg-white shadow-sm">
      <h2 className="text-lg font-semibold text-slate-900">Hello from Bun!</h2>
      <p className="mt-2 text-sm text-slate-600">
        This component was bundled individually by the Bun build script.
      </p>
    </section>
  );
}

createRoot(document.getElementById("hello-world-root")!).render(<HelloWorld />);
