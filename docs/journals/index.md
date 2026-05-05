# Journal Presets

A journal preset encodes a specific journal's official figure requirements into a configuration PlotStyle can apply automatically. Each preset is stored as a TOML file inside the package and parsed into a typed `JournalSpec` dataclass.

A preset controls:

- **Dimensions**: single and double column widths (in mm), maximum figure height
- **Typography**: preferred font families, allowed font size range, panel label format
- **Export**: accepted file formats, minimum DPI, color space, font embedding requirement
- **Accessibility**: whether colorblind-safe or grayscale-safe figures are required
- **Line weight**: minimum stroke weight in pt

---

## Using a journal preset

Pass the journal key to `plotstyle.use()`:

```python
import plotstyle

with plotstyle.use("nature") as style:
    fig, ax = style.figure(columns=1)   # 89 mm single-column width
    ax.plot(x, y)
    style.savefig(fig, "figure1.pdf")
```

`style.figure(columns=1)` creates a figure at the journal's single-column width. Use `columns=2` for the full text width. Both values are taken directly from the journal's spec.

Overlays can be stacked on top of any preset to adjust specific settings without changing the journal's core requirements:

```python
with plotstyle.use(["nature", "minimal", "okabe-ito"]) as style:
    ...
```

See [Concepts](../concepts.md) for a full explanation of how presets, overlays, and the context manager interact.

---

## Supported journals

### Dimensions

| Key | Journal | Publisher | Single (mm) | Double (mm) | Max height (mm) |
|-----|---------|-----------|-------------|-------------|-----------------|
| `acm` | ACM | Association for Computing Machinery | 84.5 | 180.0 | 235.0 |
| `acs` | ACS (JACS) | American Chemical Society | 82.6 | 177.8 | 241.3 |
| `cell` | Cell | Cell Press | 85.0 | 174.0 | 240.0 |
| `elsevier` | Elsevier | Elsevier | 90.0 | 190.0 | 240.0 |
| `ieee` | IEEE Transactions | IEEE | 88.9 | 182.0 | 216.0 |
| `nature` | Nature | Springer Nature | 89.0 | 183.0 | 170.0 |
| `plos` | PLOS ONE | Public Library of Science | 132.0 | 190.5 | 222.3 |
| `prl` | Physical Review Letters | American Physical Society | 86.0 | 178.0 | - |
| `science` | Science | AAAS | 86.4 | 177.8 | - |
| `springer` | Springer | Springer Nature | - ‡ | - ‡ | - |
| `usenix` | USENIX | USENIX Association | 85.0 | 178.0 | 229.0 |
| `wiley` | Wiley | Wiley | 80.0 | 180.0 | - |

### Typography

| Key | Font family (in order of preference) | Size range (pt) | Target (pt) |
|-----|--------------------------------------|-----------------|-------------|
| `acm` | Linux Libertine, Times New Roman, Times | 7.0 – 9.0 | - |
| `acs` | Helvetica, Arial | 8.0 – 10.0 | - |
| `cell` | Helvetica, Arial | 7.0 – 8.0 | - |
| `elsevier` | Arial, Times New Roman | 8.0 – 12.0 | - |
| `ieee` | Times New Roman, Helvetica, Arial | 9.0 – 10.0 | - |
| `nature` | Helvetica, Arial | 5.0 – 7.0 | **7.0** |
| `plos` | Arial, Times | 8.0 – 12.0 | - |
| `prl` | Times New Roman, Times | 6.0 – 10.0 | - |
| `science` | Helvetica, Arial | 7.0 – 10.0 | - |
| `springer` | Helvetica, Arial ‡ | - ‡ | - |
| `usenix` | Times New Roman, Times, Nimbus Roman | 7.5 – 9.0 | - |
| `wiley` | Helvetica, Arial ‡ | - ‡ | - |

All journals use bold lowercase panel labels (**a**, **b**, **c**) by default. The **Target** column shows the `target_font_pt` when the journal explicitly defines a single recommended size rather than a range. Nature specifies 7 pt as its standard text size.

Font family is a preference list. PlotStyle selects the first font in the list that is installed on your system and emits a `FontFallbackWarning` if it falls back. Run `plotstyle fonts --journal <key>` to check what is available on your machine.

### Accessibility and export

| Key | Colorblind required | Grayscale required | Min line weight (pt) | Min DPI | Formats |
|-----|--------------------|--------------------|----------------------|---------|---------|
| `acm` | No | No | 0.50 | 300 | PDF, EPS |
| `acs` | No | No | 0.50 | 300 | TIFF, EPS, PDF |
| `cell` | No | No | 0.50 | 300 | TIFF, PDF, JPEG |
| `elsevier` | No | No | ‡ | 300 | TIFF, EPS, PDF |
| `ieee` | **Yes** | No | ‡ | 300 | TIFF, EPS, PDF, PNG |
| `nature` | No | No | ‡ | 300 | EPS, PDF (AI †) |
| `plos` | No | No | 0.57 | 300 | TIFF, EPS |
| `prl` | No | No | 0.50 | 300 | EPS, PDF, PNG, JPG |
| `science` | **Yes** | No | ‡ | 300 | EPS, PDF, TIFF (AI †) |
| `springer` | No | No | ‡ | 300 | TIFF, EPS, PDF |
| `usenix` | No | No | 0.50 | 300 | PDF |
| `wiley` | No | No | ‡ | 300 | TIFF, EPS |

---

## Notes

**‡ Library default or not officially defined.** For `springer`, column widths are not defined in the generic Springer guidelines - they are journal-specific. Calling `style.figure()` on `springer` raises a `RuntimeError`; use `plt.subplots(figsize=(...))` directly instead. For typography and line weight fields marked ‡, PlotStyle applies a conservative library default silently. Use `spec.is_official(field)` or `spec.assumed_fields` to check any field programmatically.

**† AI format.** Adobe Illustrator format is listed in some journal specs (Nature, Science) but Matplotlib cannot produce `.ai` files. `export_submission()` skips AI automatically and notes this in its output. If a journal requires AI, convert from the PDF or EPS output using a vector editor.

---

## Choosing a journal

Use the key that matches where you are submitting. Journal keys are lowercase and case-insensitive: `"Nature"` and `"nature"` resolve to the same spec.

If you need to compare two journals before deciding or before migrating a figure:

```bash
plotstyle diff nature science
```

Or in Python:

```python
import plotstyle
print(plotstyle.diff("nature", "science"))
```

For journals not yet in PlotStyle, use overlays only (no journal key) to apply general styling, and set `figsize` manually using your journal's published column widths.

---

## Inspect a spec

**In Python:**

```python
from plotstyle.specs import registry

spec = registry.get("ieee")
print(spec.dimensions.single_column_mm)   # 88.9
print(spec.typography.font_family)        # ['Times New Roman', 'Helvetica', 'Arial']
print(spec.export.preferred_formats)      # ['tiff', 'eps', 'pdf', 'png']
print(spec.color.colorblind_required)     # True
print(spec.assumed_fields)                # fields that use library defaults
```

**Via CLI:**

```bash
plotstyle info ieee
plotstyle diff nature ieee
plotstyle fonts --journal ieee
```

---

## Relationship to validation and export

When a journal preset is active, `style.validate(fig)` checks your figure against that journal's requirements. `style.savefig()` enforces the journal's minimum DPI and TrueType font embedding. `style.export_submission()` saves in all formats the journal accepts.

See [Validation](../guides/index.md) and [CLI reference](../cli.md) for details.

---

## Adding a new journal

See [Contributing](../contributing.md) for instructions on adding a new journal specification.
