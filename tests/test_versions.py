import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(relpath: str) -> str:
    return (ROOT / relpath).read_text()


class TestTerraformVersions(unittest.TestCase):
    def test_required_version_is_modern(self):
        content = read("provider.tf")
        self.assertNotIn('required_version = ">= 0.13"', content)
        m = re.search(r'required_version\s*=\s*"([^"]+)"', content)
        self.assertIsNotNone(m, "required_version not found in provider.tf")
        version = m.group(1)
        # Must require at least Terraform 1.3.0 (nullable variables require >= 1.1)
        self.assertRegex(version, r">=\s*1\.\d+")

    def test_aws_provider_uses_v6(self):
        content = read("provider.tf")
        self.assertNotIn('version = "~> 5.0"', content)
        self.assertRegex(content, r'version\s*=\s*"~>\s*6\.0"')

    def test_readme_matches_provider_versions(self):
        readme = read("README.md")
        self.assertNotIn("~> 5.0", readme)
        self.assertNotIn("Terraform v1.0+", readme)
        self.assertNotIn("AWS provider v5.6.2 or later", readme)
        self.assertIn("~> 6.0", readme)
        self.assertIn(">= 1.3.0", readme)

    def test_claude_md_matches_provider_versions(self):
        content = read("CLAUDE.md")
        self.assertNotIn("~>5.0", content)
        self.assertIn("~> 6.0", content)


class TestGitHubActionsVersions(unittest.TestCase):
    def test_terraform_workflow_actions_up_to_date(self):
        content = read(".github/workflows/terraform.yml")
        self.assertNotIn("actions/checkout@v3", content)
        self.assertNotIn("hashicorp/setup-terraform@v1", content)
        self.assertIn("actions/checkout@v7", content)
        self.assertIn("hashicorp/setup-terraform@v4", content)

    def test_tfsec_workflow_actions_up_to_date(self):
        content = read(".github/workflows/tfsec.yml")
        self.assertNotIn("actions/checkout@v3", content)
        self.assertNotIn("github/codeql-action/upload-sarif@v2", content)
        self.assertNotIn("9a83b5c3524f825c020e356335855741fd02745f", content)
        self.assertIn("actions/checkout@v7", content)
        self.assertIn("github/codeql-action/upload-sarif@v4", content)
        # tfsec-sarif-action pinned to v0.1.4 commit
        self.assertIn("aquasecurity/tfsec-sarif-action@21ded20e8ca120cd9d3d6ab04ef746477542a608", content)

    def test_no_stale_version_references_in_repo(self):
        """Guard against stale version strings lingering in key files."""
        stale_patterns = [
            ">= 0.13",
            "~> 5.0",
            "Terraform v1.0+",
            "v5.6.2 or later",
            "actions/checkout@v3",
            "hashicorp/setup-terraform@v1",
            "github/codeql-action/upload-sarif@v2",
        ]
        files = [
            "provider.tf",
            "README.md",
            "CLAUDE.md",
            ".github/workflows/terraform.yml",
            ".github/workflows/tfsec.yml",
            "main.tf",
            "variables.tf",
            "outputs.tf",
            "terraform.tfvars.example",
        ]
        for rel in files:
            content = read(rel)
            for pattern in stale_patterns:
                self.assertNotIn(
                    pattern,
                    content,
                    f"Stale version reference {pattern!r} found in {rel}",
                )


if __name__ == "__main__":
    unittest.main()
