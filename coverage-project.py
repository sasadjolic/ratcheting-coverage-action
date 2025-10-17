import sys
from pycobertura import Cobertura
from pycobertura.reporters import MarkdownReporter
from pycobertura.reporters import Reporter
from tabulate import tabulate

# Read input arguments:
#   coverage.py BASE_XML PR_XML OUTPUT_MD
#
# BASE_XML is the coverage for the base (trunk).
# PR_XML is the coverage for the PR.
# OUTPUT_MD is the output Markdown file name.
#
# Having both allows us to track the change in coverage.

trunk_xml = sys.argv[1]
PR_xml = sys.argv[2]
output_md = sys.argv[3]

# Calculate coverage.
cobertura_trunk = Cobertura(trunk_xml)
cobertura_PR = Cobertura(PR_xml)

class MarkdownPackagesReporter(Reporter):
  def coverage_line_rate(self):
    return [el.get("line-rate") for el in self.cobertura.xml.xpath("//coverage")][0]

  def coverage_lines_valid(self):
    return [el.get("lines-valid") for el in self.cobertura.xml.xpath("//coverage")][0]

  def coverage_lines_covered(self):
    return [el.get("lines-covered") for el in self.cobertura.xml.xpath("//coverage")][0]

  def coverage_branch_rate(self):
    return [el.get("branch-rate") for el in self.cobertura.xml.xpath("//coverage")][0]

  def coverage_branches_valid(self):
    return [el.get("branches-valid") for el in self.cobertura.xml.xpath("//coverage")][0]

  def coverage_branches_covered(self):
    return [el.get("branches-covered") for el in self.cobertura.xml.xpath("//coverage")][0]

  def packages_line_rates(self):
    return [el.get("line-rate") for el in self.cobertura.xml.xpath("//package")]

  def packages_branch_rates(self):
    return [el.get("branch-rate") for el in self.cobertura.xml.xpath("//package")]

  def summarize(self):
    packages = self.cobertura.packages()

    line_rates = self.packages_line_rates()
    branch_rates = self.packages_branch_rates()
    health = []

    for index, package in enumerate(packages):
      line_rate = float(line_rates[index])
      branch_rate = float(branch_rates[index])
      if line_rate >= 0.9 and branch_rate >= 0.9:
        health.append("✅")
      else:
        health.append("❌")

      line_rates[index] = f"{line_rate:.2%}"
      branch_rates[index] = f"{branch_rate:.2%}"

    summary_lines = {
      "Package": packages.copy(),
      "Line Rate": line_rates.copy(),
      "Branch Rate": branch_rates.copy(),
      "Health": health.copy(),
    }

    clr = float(self.coverage_line_rate())
    cbr = float(self.coverage_branch_rate())
    ch = "❌"
    if clr >= 0.9 and cbr >= 0.9:
      ch = "✅"

    clv = int(self.coverage_lines_valid())
    clc = int(self.coverage_lines_covered())
    cbv = int(self.coverage_branches_valid())
    cbc = int(self.coverage_branches_covered())

    summary_lines["Package"].append("**Summary**")
    summary_lines["Line Rate"].append(f"**{clr:.2%}**" + f" ({clc}/{clv})")
    summary_lines["Branch Rate"].append(f"**{cbr:.2%}**" + f" ({cbc}/{cbv})")
    summary_lines["Health"].append(ch)

    return summary_lines

  def generate(self):
    summary_lines = self.summarize()
    return tabulate(summary_lines, headers=["Package", "Line Rate", "Branch Rate", "Health"], tablefmt="github")

# Generate Markdown report.
packages_reporter = MarkdownPackagesReporter(cobertura_PR)
packages_report = packages_reporter.generate()
files_reporter = MarkdownReporter(cobertura_PR)
files_report = files_reporter.generate()

# Open output Markdown file.
f = open(output_md, 'w')

print("# Project Coverage", file=f)
print("", file=f)
print("_If project coverage is below 90%, each pull request must increase it; if at or above 90%, coverage must not decrease._", file=f)
print("", file=f)

print("<details>", file=f)
print("  <summary>👉 Click to expand coverage findings</summary>", file=f)
print("", file=f)
print("## Package coverage details", file=f)
print("", file=f)
print(packages_report, file=f)
print("", file=f)
print("## File coverage details", file=f)
print("", file=f)
print(files_report, file=f)
print("", file=f)
print("</details>", file=f)

print("", file=f)
print("## Summary", file=f)
print("", file=f)
print(f"- **Line Coverage**: Base {cobertura_trunk.line_rate():.2%} → PR {cobertura_PR.line_rate():.2%} **Δ {(cobertura_PR.line_rate() - cobertura_trunk.line_rate()):.2%}**", file=f)
print(f"- **Branch Coverage**: Base {cobertura_trunk.branch_rate():.2%} → PR {cobertura_PR.branch_rate():.2%} **Δ {(cobertura_PR.branch_rate() - cobertura_trunk.branch_rate()):.2%}**", file=f)

# Determine the best exit code to use.
status = 0

# Policy: If project coverage is below 90%, each pull request must increase it.
if cobertura_PR.line_rate() < 0.9 or cobertura_PR.branch_rate() < 0.9:
  if cobertura_PR.line_rate() <= cobertura_trunk.line_rate() or cobertura_PR.branch_rate() <= cobertura_trunk.branch_rate():
    # Project coverage did not improve.
    status = 1 # Exit with status code 1

# Policy: If project coverage is at or above 90%, coverage must not decrease.
if cobertura_PR.line_rate() >= 0.9 and cobertura_PR.branch_rate() >= 0.9:
  if cobertura_PR.line_rate() < cobertura_trunk.line_rate() or cobertura_PR.branch_rate() < cobertura_trunk.branch_rate():
    # Project coverage did not stay the same or improve.
    status = 1 # Exit with status code 1

# Display status.
if status == 0:
  print(f"\n✅ Project coverage policy <span style=""color:green;"">**PASSED**</span>\n", file=f)
else:
  print(f"\n❌ Project coverage policy <span style=""color:red;"">**FAILED**</span>\n", file=f)

# Close output Markdown file.
f.close()

# Report status via exit code.
sys.exit(status)
