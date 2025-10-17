#!/bin/bash

# Input Arguments
# $1 - path to the coverage file in Cobertura XML format

COVERAGE_FILE = $1

pushd head
EXIT_STATUS=0
if diff-cover $COVERAGE_FILE --fail-under=90 --format markdown:diff-coverage.md; then
  echo -e "\033[32m✅ New code coverage policy PASSED\033[0m"
  echo -e "\n✅ Diff coverage policy **PASSED**\n" > diff-coverage-status.md
else
  EXIT_STATUS=1
  echo -e "\033[31m❌ New code coverage policy FAILED\033[0m"
  echo -e "\n❌ Diff coverage policy **FAILED**\n" > diff-coverage-status.md
fi

# Extract the summary.
sed -n '/## Summary/,/- \*\*Coverage\*\*:.*$/p' diff-coverage.md > diff-coverage-summary.md
sed '/## Summary/,/- \*\*Coverage\*\*:.*$/d' diff-coverage.md | sed '1d' | sed '/---/d' > diff-coverage-raw.md

# Extract the coverage details.
echo '<details>' > diff-coverage-details.md
echo -e '  <summary>👉 Click to expand coverage findings</summary>\n' >> diff-coverage-details.md
cat diff-coverage-raw.md >> diff-coverage-details.md
echo -e '</details>\n' >> diff-coverage-details.md

# Assemble the markdown to display.
echo -e '# Diff Coverage\n\n_All new code must achieve **a minimum of 90% line and branch coverage** via automated tests._\n\n' > diff-coverage.md
cat diff-coverage-details.md >> diff-coverage.md
cat diff-coverage-summary.md >> diff-coverage.md
cat diff-coverage-status.md >> diff-coverage.md

# Clean up.
rm diff-coverage-raw.md
rm diff-coverage-details.md
rm diff-coverage-summary.md
rm diff-coverage-status.md
popd

# Exit with a pre-determined exit code status.
exit $EXIT_STATUS
