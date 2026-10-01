// Shared cause-category options for incident reports — keep this in sync with
// CAUSE_CATEGORIES in backend/routes/incidents.py.
export const CAUSE_OPTIONS: { value: string; label: string }[] = [
  { value: 'overload', label: 'Overload' },
  { value: 'short_circuit', label: 'Short circuit' },
  { value: 'ground_fault', label: 'Ground fault' },
  { value: 'equipment_failure', label: 'Equipment failure' },
  { value: 'water_moisture', label: 'Water / moisture' },
  { value: 'wear_and_tear', label: 'Wear and tear' },
  { value: 'external_power_event', label: 'External power event' },
  { value: 'human_error', label: 'Human error' },
  { value: 'unknown', label: 'Unknown' },
  { value: 'other', label: 'Other' },
];

export const CAUSE_LABELS: Record<string, string> = CAUSE_OPTIONS.reduce(
  (acc, opt) => ({ ...acc, [opt.value]: opt.label }),
  {} as Record<string, string>,
);
