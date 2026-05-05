# Core Concepts

A short explanation of how PlotStyle is structured and why it works the way it does.

---

## Mental model

PlotStyle works by translating a journal's official figure requirements into Matplotlib rcParams, applying them for the duration of a `with` block, and restoring your original settings when the block exits.

Three things happen when you call `plotstyle.use("nature")`:

1. A `JournalSpec` is loaded from a TOML file bundled in the package.
2. That spec is converted into a flat `dict` of Matplotlib rcParams and applied with `mpl.rcParams.update()`.
3. A `JournalStyle` handle is returned. It holds a snapshot of the rcParams that were overwritten so it can restore them later.

Everything else - figure sizing, palettes, validation, export - is built on top of this core snapshot-and-restore mechanism.

---

## Journal specs

Each supported journal is stored as a TOML file inside the package and parsed into a `JournalSpec` dataclass. The dataclass has six typed sub-specs:

| Sub-spec | What it covers |
|----------|----------------|
| `metadata` | Journal name, publisher, source URL, last-verified date |
| `dimensions` | Single and double column widths in mm, max height in mm |
| `typography` | Font family preference list, font size range (pt), panel label style |
| `export` | Preferred formats, minimum DPI, color space, font embedding requirement |
| `color` | Colorblind/grayscale requirements, color combinations to avoid |
| `line` | Minimum stroke weight in pt |

You rarely need to access specs directly. But you can inspect them:

```python
from plotstyle.specs import registry

spec = registry.get("nature")
print(spec.dimensions.single_column_mm)   # 89.0
print(spec.typography.font_family)        # ['Helvetica', 'Arial']
print(spec.typography.target_font_pt)     # 7.0
print(spec.export.min_dpi)               # 300
```

### Incomplete specs and library defaults

Not all journals publish complete figure guidelines. When a field is absent from a spec, PlotStyle applies a conservative library default silently. You can inspect which fields used defaults:

```python
spec = registry.get("wiley")

print(spec.assumed_fields)
# frozenset({'line.min_weight_pt', 'typography.font_family', ...})

spec.is_official("typography.min_font_pt")       # False: Wiley doesn't define this
spec.is_official("dimensions.single_column_mm")  # True: from the official guidelines
```

Dimension fields are treated differently from other fields. When a journal does not publish column widths (Springer, for example), `dimensions.single_column_mm` is `None` and calling `style.figure()` raises a `RuntimeError` with a clear message. All other settings still work. To check before calling `figure()`:

```python
if spec.is_official("dimensions.single_column_mm"):
    fig, ax = style.figure(columns=1)
else:
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
```

### The spec registry

The `SpecRegistry` loads specs lazily on first access and caches them. Lookups are case-insensitive: `"Nature"`, `"NATURE"`, and `"nature"` all resolve to the same spec.

```python
from plotstyle.specs import registry

registry.list_available()
# ['acm', 'acs', 'cell', 'elsevier', 'ieee', 'nature',
#  'plos', 'prl', 'science', 'springer', 'usenix', 'wiley']
```

---

## `plotstyle.use()` and the JournalStyle handle

`plotstyle.use()` is the primary entry point. It accepts a journal key, a list of journal and overlay keys, or overlays only:

```python
plotstyle.use("nature")                          # journal only
plotstyle.use(["nature", "notebook"])            # journal + overlay
plotstyle.use(["nature", "no-latex", "grid"])    # journal + multiple overlays
plotstyle.use(["notebook", "grid"])              # overlays only, no journal
```

When called, it:

1. Looks up the journal spec from the registry (if a journal key is present).
2. Snapshots the current values of every rcParam it is about to change.
3. Builds and applies the journal's base rcParams: fonts, sizes, line widths, DPI, tick settings.
4. Sets the journal's recommended palette as `axes.prop_cycle` so plots draw from it automatically.
5. Applies each overlay's rcParams in declaration order. Later overlays win on any key conflict.

It returns a `JournalStyle` object that holds the snapshot and exposes delegation methods so you never need to pass the journal key again inside the block.

### Context manager (primary pattern)

```python
with plotstyle.use("nature") as style:
    fig, ax = style.figure(columns=1)
    ax.plot(x, y)
    style.savefig(fig, "figure1.pdf")
# All rcParams restored here automatically
```

The `with` block calls `style.restore()` on exit, even if an exception occurs.

### Manual restore

For workflows where a context manager does not fit (for example, interactive notebook sessions):

```python
style = plotstyle.use("nature")
# ... do work ...
style.restore()
```

### Overlay-only mode

When no journal key is in the list, `style.spec` is `None`. The rcParam settings from the overlays are applied, but journal-specific methods (`validate()`, `export_submission()`, `palette()`) are unavailable and raise `RuntimeError`. `figure()` and `subplots()` fall back to Matplotlib's default figure size:

```python
with plotstyle.use(["notebook", "minimal"]) as style:
    fig, ax = style.figure()  # falls back to Matplotlib default size
```

This is useful for styling notebook figures or presentation slides without targeting a specific journal.

### LaTeX rendering mode

The `latex` keyword controls the text renderer:

| Value | Behaviour |
|-------|-----------|
| `False` (default) | Uses Matplotlib's built-in MathText renderer. No TeX installation needed. |
| `True` | Requires a `latex` binary on PATH. Raises `RuntimeError` if not found. |
| `"auto"` | Enables LaTeX when available, silently falls back to MathText otherwise. |

```python
with plotstyle.use("nature", latex=True) as style:
    ...
```

A `no-latex` overlay forces MathText even when `latex=True` is passed, unless overridden by the keyword argument (the keyword takes precedence).

---

## Overlays

Overlays are immutable rcParam patches that layer on top of a journal preset. Each overlay is stored as a TOML file and parsed into a `StyleOverlay` dataclass with a `key`, `category`, `description`, and a flat `rcparams` dict.

**Ordering rule:** overlays are applied in declaration order. The last overlay wins on any rcParam key conflict. This lets you override specific settings predictably:

```python
# "tol-bright" overrides the color cycle set by "nature"
with plotstyle.use(["nature", "tol-bright"]) as style:
    ...
```

Overlays are organized into five categories:

| Category | Purpose | Examples |
|----------|---------|---------|
| `color` | Replace the default color cycle | `okabe-ito`, `tol-bright`, `tol-muted`, `tol-vibrant`, `tol-light`, `tol-high-contrast`, `safe-grayscale`, `tol-rainbow-1` to `tol-rainbow-23` |
| `context` | Scale settings for the output medium | `notebook`, `presentation`, `minimal`, `high-vis` |
| `rendering` | Control LaTeX, PGF, and grid rendering | `no-latex`, `latex-sans`, `grid`, `pgf`, `si-units` |
| `plot-type` | Optimize for a specific chart type | `bar`, `scatter` |
| `script` | Add font support for non-Latin text | `cjk-simplified`, `cjk-traditional`, `cjk-japanese`, `cjk-korean`, `russian`, `turkish` |

Discover overlays programmatically:

```python
plotstyle.list_overlays()                     # all overlays, sorted
plotstyle.list_overlays(category="context")   # filter by category
```

---

## Figure sizing

`style.figure()` and `style.subplots()` look up the journal's column width from the spec, convert it from millimetres to inches, and pass it to Matplotlib as `figsize`.

- `columns=1`: single-column width (89 mm for Nature, 86.4 mm for Science)
- `columns=2`: full text width (183 mm for Nature, 177.8 mm for Science)

The default height is calculated using the **golden ratio** (width / 1.618). Override it:

```python
fig, ax = style.figure(columns=1, aspect=1.0)   # square figure
fig, ax = style.figure(columns=2, aspect=2.5)   # wide figure
```

If the journal's dimensions are not officially defined, `style.figure()` raises a `RuntimeError`. In that case, pass an explicit `figsize` to `plt.subplots()` instead.

### Panel labels

`style.subplots()` adds panel labels automatically. The label format (case and weight) follows the journal spec's `panel_label_case` and `panel_label_weight` fields. The default for all journals that do not specify otherwise is bold lowercase: **a**, **b**, **c**, **d**.

Pass `panels=False` to suppress labels entirely.

---

## Color palettes

PlotStyle maps each journal to a colorblind-safe palette and sets it as the default `axes.prop_cycle` when `use()` is called. Plots draw from it without any `color=` argument:

```python
with plotstyle.use("nature") as style:
    ax.plot(x, y1)   # first Okabe-Ito color
    ax.plot(x, y2)   # second Okabe-Ito color
```

The journal-to-palette mapping:

| Journals | Default palette |
|---------|-----------------|
| Nature, PLOS, Cell | Okabe-Ito |
| ACS, Elsevier, Springer | Tol Bright |
| PRL, Wiley | Tol Muted |
| Science | Tol Vibrant |
| IEEE | Safe Grayscale |

To get explicit color values, use `style.palette()` or the top-level `plotstyle.palette()`:

```python
colors = style.palette(n=4)
# ['#E69F00', '#56B4E9', '#009E73', '#F0E442']
```

Palettes cycle automatically if you request more colors than the palette contains.

For grayscale-safe figures, `with_markers=True` returns `(color, linestyle, marker)` tuples so each series remains distinguishable in black-and-white print:

```python
for color, linestyle, marker in style.palette(n=3, with_markers=True):
    ax.plot(x, y, color=color, linestyle=linestyle, marker=marker)
```

A color overlay applied on top of a journal replaces the automatic palette. For example, `use(["ieee", "okabe-ito"])` applies IEEE's grayscale defaults first, then replaces the color cycle with Okabe-Ito.

---

## Validation

`style.validate(fig)` runs a set of checks against a figure and returns a `ValidationReport`. Checks cover:

| Check | What it verifies |
|-------|-----------------|
| Dimensions | Figure width and height against journal limits |
| Typography | Font sizes within the journal's allowed range |
| Lines | Stroke weights above the journal's minimum |
| Colors | Avoided combinations, colorblind and grayscale compliance |
| Export | DPI and font embedding (fonttype) |

Each failed check includes a `fix_suggestion`. The report has three properties:

```python
report = style.validate(fig)
report.passed     # True if no FAIL status in any check
report.failures   # list of CheckResult with FAIL status
report.warnings   # list of CheckResult with WARN status
print(report)     # formatted table of all checks
```

---

## Export safety

`style.savefig()` and `plotstyle.savefig()` wrap `Figure.savefig()` with two unconditional guarantees:

- **TrueType font embedding**: `pdf.fonttype` and `ps.fonttype` are always set to `42` for the duration of the save call, preventing Type 3 fonts that most journal submission portals reject. This cannot be overridden by overlays.
- **Minimum DPI**: when a journal spec is active, its `export.min_dpi` is enforced. Passing a lower DPI is silently raised to the minimum.

Both settings are scoped to the single save call and do not persist.

---

## Migration

`plotstyle.diff()` compares two journal specs field by field and returns a `SpecDiff` that lists every requirement that differs:

```python
result = plotstyle.diff("nature", "science")
print(result)
```

`plotstyle.migrate()` re-styles an existing figure in place for a different journal:

1. Applies the target journal's rcParams.
2. Resizes the figure to the target journal's column width, preserving aspect ratio.
3. Rescales all text proportionally, clamping to the target's font size range.

```python
plotstyle.migrate(fig, from_journal="nature", to_journal="science")
```

---

## Matplotlib native style integration

At import time, PlotStyle registers all journal presets and overlays as native Matplotlib styles under a `plotstyle.` prefix. This lets you use them with Matplotlib's built-in style API:

```python
import matplotlib.pyplot as plt

plt.style.use("plotstyle.nature")
plt.style.use(["plotstyle.nature", "plotstyle.notebook"])

with plt.style.context("plotstyle.ieee"):
    fig, ax = plt.subplots()
```

Registered styles are rcParam-only snapshots built without LaTeX. They do not provide journal-aware figure sizing, validation, or export safety. Use `plotstyle.use()` for those features; the native style integration is for quick exploration only.
