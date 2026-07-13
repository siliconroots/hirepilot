"use client";

import type { LocationCatalog, LocationPreferencesValue } from "@/lib/locations";
import { citiesForCountry, toggleListValue, sanitizePreferredCities } from "@/lib/locations";

const inputClassName = "hp-input";

export function LocationPreferencesFields({
  catalog,
  value,
  onChange,
}: {
  catalog: LocationCatalog;
  value: LocationPreferencesValue;
  onChange: (value: LocationPreferencesValue) => void;
}) {
  const cityOptions = value.preferred_countries.flatMap((country) => citiesForCountry(catalog, country));
  const uniqueCities = Array.from(new Set(cityOptions));
  const selectedCities = sanitizePreferredCities(catalog, value.preferred_cities, value.preferred_countries);

  return (
    <div className="grid gap-5">
      <div>
        <label className="text-xs uppercase tracking-[0.18em] text-hp-faint">Country you belong to</label>
        <select
          value={value.home_country}
          onChange={(event) => onChange({ ...value, home_country: event.target.value })}
          className={`${inputClassName} mt-2`}
        >
          {catalog.countries.map((country) => (
            <option key={country.name} value={country.name}>
              {country.name}
            </option>
          ))}
        </select>
      </div>

      <div>
        <p className="text-xs uppercase tracking-[0.18em] text-hp-faint">Countries you want jobs in</p>
        <div className="mt-3 flex flex-wrap gap-2">
          {catalog.countries.map((country) => (
            <FilterChip
              key={country.name}
              active={value.preferred_countries.includes(country.name)}
              label={country.name}
              onClick={() =>
                onChange({
                  ...value,
                  preferred_countries: toggleListValue(value.preferred_countries, country.name),
                })
              }
            />
          ))}
        </div>
      </div>

      <div>
        <p className="text-xs uppercase tracking-[0.18em] text-hp-faint">Cities / regions of interest</p>
        <div className="mt-3 flex flex-wrap gap-2">
          {uniqueCities.map((city) => (
            <FilterChip
              key={city}
              active={selectedCities.includes(city)}
              label={city}
              onClick={() =>
                onChange({
                  ...value,
                  preferred_cities: toggleListValue(selectedCities, city),
                })
              }
            />
          ))}
        </div>
      </div>

      <div>
        <p className="text-xs uppercase tracking-[0.18em] text-hp-faint">Work mode</p>
        <div className="mt-3 flex flex-wrap gap-2">
          {catalog.work_modes.map((mode) => (
            <FilterChip
              key={mode}
              active={value.preferred_work_mode.includes(mode)}
              label={mode}
              onClick={() =>
                onChange({
                  ...value,
                  preferred_work_mode: toggleListValue(value.preferred_work_mode, mode),
                })
              }
            />
          ))}
        </div>
      </div>

      <div className="grid gap-3">
        <label className="flex items-center gap-3 rounded-2xl border border-hp-border bg-hp-surface-strong p-4 text-sm text-hp-text-secondary">
          <input
            type="checkbox"
            checked={value.remote_only}
            onChange={(event) => onChange({ ...value, remote_only: event.target.checked })}
          />
          Remote jobs only
        </label>
        <label className="flex items-center gap-3 rounded-2xl border border-hp-border bg-hp-surface-strong p-4 text-sm text-hp-text-secondary">
          <input
            type="checkbox"
            checked={value.include_global_remote}
            onChange={(event) => onChange({ ...value, include_global_remote: event.target.checked })}
          />
          Include global remote roles
        </label>
      </div>
    </div>
  );
}

function FilterChip({ active, label, onClick }: { active: boolean; label: string; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-full border px-3 py-1.5 text-xs transition ${
        active
          ? "border-hp-accent/40 bg-hp-accent-soft text-hp-accent-text"
          : "border-hp-border bg-hp-surface-strong text-hp-muted hover:border-hp-accent/30"
      }`}
    >
      {label}
    </button>
  );
}

export type { LocationPreferencesValue };
