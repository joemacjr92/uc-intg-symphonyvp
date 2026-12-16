import unittest
from pathlib import Path


class BuildWorkflowContractTests(unittest.TestCase):
    def test_package_workflow_requires_authoritative_test_branch(self):
        workflow = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "package-arm64.yml"
        )
        source = workflow.read_text(encoding="utf-8")

        self.assertIn('if [[ "$TESTS_REF" != "tests-and-docs" ]]; then', source)
        self.assertIn(
            'if [[ "$TESTS_REF" == "$PACKAGE_WORKFLOW_REF" ]]; then',
            source,
        )
        self.assertIn("ref: ${{ inputs.tests_ref }}", source)

if __name__ == "__main__":
    unittest.main()
