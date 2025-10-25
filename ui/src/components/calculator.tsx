import "@/styles/globals.css";
import { createRoot } from "react-dom/client";
import { useToolInput, useToolOutput } from "../use-openai-global";
import { useState, useEffect } from "react";

interface CalculatorInput {
  value1: number;
  value2: number;
  operation: string;
}

interface CalculatorOutput {
  result: number | null;
  expression: string;
  error?: string | null;
}

function Calculator() {
  const input = useToolInput() as CalculatorInput | null;
  const output = useToolOutput() as CalculatorOutput | null;

  const [value1, setValue1] = useState<string>("");
  const [value2, setValue2] = useState<string>("");
  const [operation, setOperation] = useState<string>("add");

  useEffect(() => {
    if (input) {
      setValue1(input.value1?.toString() || "");
      setValue2(input.value2?.toString() || "");
      setOperation(input.operation || "add");
    }
  }, [input]);

  const operations = [
    { value: "add", label: "Addition (+)", symbol: "+" },
    { value: "subtract", label: "Subtraction (-)", symbol: "-" },
    { value: "multiply", label: "Multiplication (×)", symbol: "×" },
    { value: "divide", label: "Division (÷)", symbol: "÷" },
    { value: "power", label: "Power (^)", symbol: "^" },
    { value: "modulo", label: "Modulo (%)", symbol: "%" },
  ];

  const selectedOp = operations.find((op) => op.value === operation);

  return (
    <section className="p-6 rounded-lg bg-white shadow-sm max-w-md mx-auto">
      <h2 className="text-xl font-semibold text-slate-900 mb-4 text-center">
        Calculator
      </h2>

      <div className="space-y-4">
        {/* Input Values */}
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              First Value
            </label>
            <input
              type="number"
              value={value1}
              onChange={(e) => setValue1(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter number"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Second Value
            </label>
            <input
              type="number"
              value={value2}
              onChange={(e) => setValue2(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter number"
            />
          </div>
        </div>

        {/* Operation Selection */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">
            Operation
          </label>
          <div className="grid grid-cols-2 gap-2">
            {operations.map((op) => (
              <label
                key={op.value}
                className={`flex items-center p-2 rounded border cursor-pointer transition-colors ${
                  operation === op.value
                    ? "bg-blue-50 border-blue-300 text-blue-700"
                    : "bg-white border-slate-300 hover:bg-slate-50"
                }`}
              >
                <input
                  type="radio"
                  name="operation"
                  value={op.value}
                  checked={operation === op.value}
                  onChange={(e) => setOperation(e.target.value)}
                  className="sr-only"
                />
                <span className="text-sm font-mono mr-2">{op.symbol}</span>
                <span className="text-xs">{op.label.split(" (")[0]}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Expression Display */}
        {value1 && value2 && selectedOp && (
          <div className="bg-slate-50 p-3 rounded-md">
            <div className="text-sm text-slate-600 mb-1">Expression:</div>
            <div className="font-mono text-lg text-slate-800">
              {value1} {selectedOp.symbol} {value2}
            </div>
          </div>
        )}

        {/* Result Display */}
        {output && (
          <>
            {output.error ? (
              <div className="bg-red-50 border border-red-200 p-4 rounded-md">
                <div className="text-sm text-red-600 mb-1">Error:</div>
                <div className="text-red-800 font-medium mb-2">
                  {output.error}
                </div>
                {output.expression && (
                  <div className="text-sm text-red-600 font-mono">
                    {output.expression}
                  </div>
                )}
              </div>
            ) : (
              <div className="bg-green-50 border border-green-200 p-4 rounded-md">
                <div className="text-sm text-green-600 mb-1">Result:</div>
                <div className="font-mono text-2xl text-green-800 font-bold">
                  {output.result}
                </div>
                {output.expression && (
                  <div className="text-sm text-green-600 mt-2">
                    {output.expression}
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {/* Current Input Values Display */}
        {input && (
          <div className="text-xs text-slate-500 mt-4 p-2 bg-slate-50 rounded">
            <strong>Current Input:</strong> {input.value1} {selectedOp?.symbol}{" "}
            {input.value2} (operation: {input.operation})
          </div>
        )}
      </div>
    </section>
  );
}

createRoot(document.getElementById("calculator-root")!).render(<Calculator />);
