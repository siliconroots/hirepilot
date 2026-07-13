"use client";

export type LocationCatalog = {
  countries: Array<{ name: string; code: string; cities: string[] }>;
  work_modes: string[];
};

export type LocationPreferencesValue = {
  home_country: string;
  preferred_countries: string[];
  preferred_cities: string[];
  preferred_work_mode: string[];
  remote_only: boolean;
  include_global_remote: boolean;
};

export function citiesForCountry(catalog: LocationCatalog, country: string): string[] {
  return catalog.countries.find((item) => item.name === country)?.cities || [];
}

export function toggleListValue(values: string[], value: string): string[] {
  return values.includes(value) ? values.filter((item) => item !== value) : [...values, value];
}

/** Remove country names that were incorrectly saved as cities (e.g. "India" from resume parsing). */
export function sanitizePreferredCities(catalog: LocationCatalog, cities: string[], countries: string[]): string[] {
  const countryNames = new Set(catalog.countries.map((country) => country.name.toLowerCase()));
  countries.forEach((country) => countryNames.add(country.toLowerCase()));
  return cities.filter((city) => city.trim() && !countryNames.has(city.trim().toLowerCase()));
}
