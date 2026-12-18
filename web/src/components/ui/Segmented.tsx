import React, { useId } from "react";

export interface SegmentedOption<T extends string = string> {
  label: string;
  value: T;
}

export interface SegmentedProps<T extends string = string> {
  options: SegmentedOption<T>[];
  value: T;
  onChange: (value: T) => void;
  className?: string;
  label?: string;
  disabled?: boolean;
}

export function Segmented<T extends string = string>({
  options,
  value,
  onChange,
  className = "",
  label,
  disabled = false,
}: SegmentedProps<T>) {
  const group = useId();
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      {label && (
        <span className="text-xs font-medium text-[var(--color-text-secondary)]">
          {label}
        </span>
      )}
      <div
        role="radiogroup"
        aria-label={label}
        className="inline-flex p-1 rounded-[var(--radius-input)] bg-[var(--color-surface-muted)] border border-[var(--color-border)] select-none"
      >
        {options.map((option) => {
          const isSelected = option.value === value;
          return (
            <label key={option.value} className={`relative flex-1 min-h-[36px] grid place-items-center px-3.5 py-1.5 text-center text-xs font-medium rounded-[calc(var(--radius-input)-4px)] transition-colors duration-150 cursor-pointer focus-within:ring-2 focus-within:ring-focus ${
                isSelected
                  ? "bg-[var(--color-surface)] text-[var(--color-ink)] shadow-xs"
                  : "text-[var(--color-text-secondary)] hover:text-[var(--color-ink)]"
              } ${disabled ? "cursor-not-allowed opacity-60" : ""}`}>
              <input type="radio" className="absolute inset-0 m-0 h-full w-full cursor-pointer opacity-0" name={group} value={option.value}
                checked={isSelected} onChange={() => onChange(option.value)} disabled={disabled} />
              {option.label}
            </label>
          );
        })}
      </div>
    </div>
  );
}
