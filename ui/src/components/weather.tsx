import "@/styles/globals.css";
import { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { useToolInput, useToolOutput } from "../use-openai-global";

interface WeatherInput {
  city: string;
  temperature_unit?: "celsius" | "fahrenheit";
}

interface WeatherOutput {
  city: string;
  resolved_name?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  timezone?: string | null;
  temperature?: number | null;
  apparent_temperature?: number | null;
  temperature_unit: string;
  humidity?: number | null;
  wind_speed?: number | null;
  wind_speed_unit?: string | null;
  weather_code?: number | null;
  weather_description?: string | null;
  observation_time?: string | null;
  error?: string | null;
}

function WeatherWidget() {
  const input = useToolInput() as WeatherInput | null;
  const output = useToolOutput() as WeatherOutput | null;

  const [city, setCity] = useState<string>(input?.city ?? "");
  const [unit, setUnit] = useState<"celsius" | "fahrenheit">(
    input?.temperature_unit ?? "celsius",
  );

  useEffect(() => {
    if (input?.city) {
      setCity(input.city);
    }
    if (input?.temperature_unit) {
      setUnit(input.temperature_unit);
    }
  }, [input?.city, input?.temperature_unit, input]);

  const displayLocation = output?.resolved_name ?? output?.city ?? city;

  const formattedObservationTime = useMemo(() => {
    if (!output?.observation_time) {
      return null;
    }
    const parsed = new Date(output.observation_time);
    if (Number.isNaN(parsed.getTime())) {
      return output.observation_time;
    }
    return parsed.toLocaleString(undefined, {
      hour: "numeric",
      minute: "2-digit",
      month: "short",
      day: "numeric",
    });
  }, [output?.observation_time]);

  const renderWeatherDetails = () => {
    if (!output) {
      return (
        <div className="text-sm text-slate-500 bg-slate-50 border border-dashed border-slate-200 p-4 rounded-md">
          Weather details will appear here once the tool finishes fetching the
          current conditions.
        </div>
      );
    }

    if (output.error) {
      return (
        <div className="border border-red-200 bg-red-50 p-4 rounded-md">
          <p className="text-sm text-red-700 font-medium mb-2">Unable to load</p>
          <p className="text-sm text-red-600">{output.error}</p>
        </div>
      );
    }

    return (
      <div className="space-y-4">
        <div className="bg-gradient-to-br from-sky-50 to-blue-50 border border-sky-100 rounded-xl p-5 shadow-inner">
          <div className="text-slate-500 text-xs uppercase tracking-wide">
            Current Conditions
          </div>
          <div className="flex items-end justify-between mt-3">
            <div>
              <div className="text-4xl font-bold text-slate-900">
                {output.temperature?.toFixed(1)}
                <span className="text-2xl font-medium text-slate-500 ml-1">
                  {output.temperature_unit}
                </span>
              </div>
              {output.apparent_temperature !== null &&
                output.apparent_temperature !== undefined && (
                  <div className="text-sm text-slate-600 mt-1">
                    Feels like {output.apparent_temperature.toFixed(1)}{" "}
                    {output.temperature_unit}
                  </div>
                )}
            </div>
            <div className="text-right">
              <div className="text-base font-semibold text-slate-800">
                {output.weather_description ?? "Current weather"}
              </div>
              {formattedObservationTime && (
                <div className="text-xs text-slate-500">
                  Observed {formattedObservationTime}
                </div>
              )}
              {output.timezone && (
                <div className="text-xs text-slate-400">
                  Timezone: {output.timezone}
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="text-xs uppercase tracking-wide text-slate-400">
              Humidity
            </div>
            <div className="text-lg font-semibold text-slate-900">
              {output.humidity !== null && output.humidity !== undefined
                ? `${output.humidity}%`
                : "—"}
            </div>
          </div>
          <div className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="text-xs uppercase tracking-wide text-slate-400">
              Wind
            </div>
            <div className="text-lg font-semibold text-slate-900">
              {output.wind_speed !== null && output.wind_speed !== undefined
                ? `${output.wind_speed.toFixed(1)} ${
                    output.wind_speed_unit ?? "mph"
                  }`
                : "—"}
            </div>
          </div>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
          <div className="text-xs uppercase tracking-wide text-slate-400 mb-2">
            Location Details
          </div>
          <dl className="space-y-2 text-sm text-slate-600">
            <div className="flex justify-between">
              <dt className="font-medium text-slate-700">City</dt>
              <dd>{displayLocation ?? "Unknown"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="font-medium text-slate-700">Coordinates</dt>
              <dd>
                {output.latitude !== null &&
                output.latitude !== undefined &&
                output.longitude !== null &&
                output.longitude !== undefined
                  ? `${output.latitude.toFixed(2)}, ${output.longitude.toFixed(2)}`
                  : "Not available"}
              </dd>
            </div>
          </dl>
        </div>
      </div>
    );
  };

  return (
    <section className="p-6 rounded-xl bg-white shadow-sm border border-slate-100 max-w-xl mx-auto">
      <h2 className="text-2xl font-semibold text-slate-900 mb-1 text-center">
        Weather
      </h2>
      <p className="text-sm text-slate-600 mb-6 text-center">
        View the latest conditions for cities around the world.
      </p>

      <div className="space-y-5">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            City
          </label>
          <input
            type="text"
            value={city}
            onChange={(event) => setCity(event.target.value)}
            placeholder="e.g. London, New York, Tokyo"
            className="w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-transparent"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Temperature Unit
          </label>
          <select
            value={unit}
            onChange={(event) =>
              setUnit(event.target.value as "celsius" | "fahrenheit")
            }
            className="w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-transparent bg-white"
          >
            <option value="celsius">Celsius (°C)</option>
            <option value="fahrenheit">Fahrenheit (°F)</option>
          </select>
        </div>

        {renderWeatherDetails()}

        {input && (
          <div className="text-xs text-slate-500 bg-slate-50 border border-slate-200 rounded-md p-3">
            <div className="font-semibold text-slate-600 mb-1">
              Current Input
            </div>
            <div>City: {input.city}</div>
            <div>Unit: {input.temperature_unit ?? "celsius"}</div>
          </div>
        )}
      </div>
    </section>
  );
}

const container = document.getElementById("weather-root");

if (container) {
  const root = createRoot(container);
  root.render(<WeatherWidget />);
}
