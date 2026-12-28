# Design system: U.S. Consumer Insights

## Overview

The dashboard is an evidence workspace for consumer insights managers. The visual system supports reading results, checking their bases, and moving from an estimate to a business question. Reports and slides use the same restrained identity.

## Colors

- Deep navy `#172c45` for headings and primary text; sidebar `#142b42` for navigation.
- Teal `#087c83` for analytical marks and active controls.
- Light neutral `#f7f9fa` for the main surface; fine rules use `#dce6ea`.
- Amber identifies a methodological caution or a national reference marker; it is not a decorative accent.

## Typography

The application uses Streamlit's configured sans-serif interface. Headings are compact, with a clear size and weight hierarchy. Figures use tabular numerals where available. Report and slide typography favors familiar sans-serif fonts, readable source notes, and concise labels.

## Layout

Use a wide reading area, clear section spacing, and rules rather than nested cards or shadows. On narrow screens, columns stack and navigation collapses. Reports and slides should leave room around charts and keep sources near the data.

## Components

Use native navigation, radio buttons, select boxes, tabs, expanders, and tables. Data tables accompany charts. Methodological notes use a restrained full-border caution surface. Preserve visible focus indicators and recovery instructions for missing outputs.

## Data visualization

Use teal for primary estimates and a muted contrasting color for comparisons. Show the population, weighted measure, and relevant denominator. Distinguish observed from standardized estimates and avoid implying causation or precision not supported by the survey.

## Accessibility

Use descriptive labels, semantic tables, readable contrast, and keyboard-visible focus. Do not rely on hover alone. Targeted checks do not constitute full screen-reader or WCAG certification.

## Responsive behavior

Long chart labels wrap and tables can scroll horizontally. Desktop and emulated mobile layouts have been reviewed; physical-device and complete assistive-technology testing remain unverified.
